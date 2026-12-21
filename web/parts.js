/* Optional parts checks. Uploaded PDFs stay in a separate local workspace. */
window.createPartsDesk = ({ input, form, autosize, openAdmin, closeAdmin, escapeHTML }) => {
    const mode = document.getElementById("chat-mode");
    const tools = document.getElementById("parts-tools");
    const previous = new Map();
    let last = null;
    const placeholder = input.placeholder;
    const example = "Manufacturer SKYVALE part SV-170 is backordered. What official substitute fits model FAN-72 and can branch CEDAR buy it as of 2026-07-14?";
    const uploadButton = document.getElementById("parts-upload");
    const exampleButton = document.getElementById("parts-example");
    const update = () => {
        tools.hidden = mode.value === "agent";
        if (!tools.hidden) {
            getJSON("/parts/uploads").then(({showcase, documents}) => {
                uploadButton.textContent = showcase ? "View PDFs" : "Upload PDFs";
                exampleButton.textContent = documents.length ? "Use example" : "Load example PDFs";
            }).catch(() => {});
        }
        input.placeholder = tools.hidden ? placeholder : "Enter a part check or use the example.";
    };
    mode.addEventListener("change", update);
    document.getElementById("parts-upload").addEventListener("click", openAdmin);
    const fill = (value) => {
        input.value = value;
        autosize();
        input.focus();
    };
    exampleButton.addEventListener("click", async () => {
        exampleButton.disabled = true;
        try {
            const {showcase, documents} = await getJSON("/parts/uploads");
            if (!showcase && !documents.length) {
                await getJSON("/parts/example", {method: "POST", headers: {"X-Graph-Example": "skyvale"}});
            }
            exampleButton.textContent = "Use example";
            fill(example);
        } catch (err) {
            exampleButton.textContent = "Retry example";
            exampleButton.title = err.message;
        } finally { exampleButton.disabled = false; }
    });

    const graph = (citations, day) => {
        const node = (data) => `<span class="desk-node"><small>${escapeHTML(data.kind)}</small>
            ${escapeHTML(data.id)}</span>`;
        const edges = citations.filter(c => c.record.edge).map(c => {
            const { edge, value, part, branch } = c.record;
            const predicate = {
                replaces: "replaces", fits: "fits", approved_for: "approved for " + part,
                stock: `${value} units at ${branch}`,
            }[edge.type];
            const denial = value === "NO" ? "Denied / " : "";
            const { start, end } = c.record;
            const validity = start > day ? `Starts ${start} / `
                : end !== "OPEN" && end < day ? `Expired ${end} / ` : "";
            return `<div class="desk-edge">${node(edge.from)}
                <span class="desk-predicate">${escapeHTML(validity + denial + predicate)} &rarr;</span>
                ${node(edge.to)} [${c.id}]</div>`;
        });
        return edges.length ? `<details class="desk-graph">
            <summary>View relationships (${edges.length})</summary>${edges.join("")}</details>` : "";
    };

    const render = (ev, question) => {
        const { evidence, citations } = ev;
        const { steps, scope, status, retrieval } = evidence;
        const comparison = evidence.mode === "parts_hybrid" && scope?.task === "buy";
        const label = { supported: comparison ? "Candidate from search" : "Supported route", review: "Needs review",
                        blocked: "Route blocked", lookup: "Record found" };
        const key = JSON.stringify([evidence.mode, question]);
        const prior = previous.get(key);
        previous.set(key, ev);
        last = { question, mode: evidence.mode };
        const route = status === "supported" ? ` · ${evidence.part} via ${evidence.supplier}` :
            status === "lookup" ? "" : " · No purchase recommended";
        const title = retrieval.traversed ? "Graph + hybrid" : "Hybrid search";
        const context = scope ? [scope.manufacturer, scope.part, scope.model, scope.branch,
            scope.supplier, scope.day].filter(Boolean).join(" · ") : "";
        let delta = "";
        if (prior) {
            const before = prior.evidence;
            const proofIds = (result, step) => result.citations
                .filter(c => step.citations.includes(c.id))
                .map(c => [c.record.source.sha256, c.record.page, c.record.line].join("/"))
                .sort().join(",");
            const edits = steps.filter((s, i) => {
                const prev = before.steps[i];
                return prev && (s.detail !== prev.detail || s.state !== prev.state
                    || proofIds(prior, prev) !== proofIds(ev, s));
            });
            const changed = edits.map(s => {
                const first = citations.find(c => c.id === s.citations[0]);
                return first ? `${s.name} · ${first.source_id} r${first.record.source.revision}, p.${first.record.page}`
                    : s.detail;
            });
            const summary = before.status === status ? label[status]
                : `${label[before.status]} → ${label[status]}`;
            const difference = changed.length ? changed.join(" · ") : "Same checks and decision";
            delta = `<div class="desk-delta"><b>Since your last check</b> ${escapeHTML(summary)}
                <div>${escapeHTML(difference)}</div></div>`;
        }
        const checks = steps.map((s, i) => `
            <li class="desk-step desk-${s.state}">
                <span class="desk-index">${i + 1}</span>
                <span><strong>${escapeHTML(s.name)}</strong> ${escapeHTML(s.detail)}
                    ${s.citations.map(id => "[" + id + "]").join(" ")}</span>
            </li>`).join("");
        return `<section class="desk-result">
            <div class="desk-caption">${title} · Fictional records</div>
            <strong class="desk-outcome desk-${status}">${label[status]}${escapeHTML(route)}</strong>
            <div class="desk-scope">${escapeHTML(context)}</div>
            ${delta}
            <ol class="desk-path">${checks}</ol>
            ${retrieval.traversed ? graph(citations, scope.day) : ""}
            ${comparison ? '<div class="desk-notice">Comparison only. Hybrid search can miss conflicting records on other pages.</div>' : ""}
            <div class="desk-note">No live stock check or order. Only dated evidence from uploaded PDFs is used.</div>
        </section>`;
    };

    const proof = (record) => {
        const s = record.source;
        const interval = !record.issue && !record.relation ? "Reference only" : record.start ? `${record.start} to ${record.end}` : "Unresolved interval";
        return `<div class="desk-note">${escapeHTML(s.issuer)} · ${escapeHTML(interval)}</div>
            <details class="desk-hash"><summary>Provenance</summary>
            ${escapeHTML(s.ontology)} · ${escapeHTML(s.extractor)}<br>
            Document effective ${escapeHTML(s.effective)}${s.supersedes ? " · supersedes r" + s.supersedes : ""}
            ${s.distributor ? " · distributed by " + escapeHTML(s.distributor) : ""}<br>
            SHA-256 <code>${escapeHTML(s.sha256)}</code></details>`;
    };

    const rerun = (target) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "cite-open-source desk-rerun";
        button.textContent = "Run same check";
        button.addEventListener("click", () => {
            closeAdmin();
            mode.value = target.mode;
            update();
            fill(target.question);
            form.requestSubmit();
        });
        return button;
    };

    const details = (result) => {
        const { source, rows, issues = [], changes = [], conflicts = [] } = result;
        const lines = [...rows, ...issues, ...(result.references || [])].sort((a,b) => a.page - b.page);
        const notices = [...changes, ...conflicts.map(c =>
            `Possible conflict on p.${c.page}, line ${c.line} with ${c.other} r${c.revision}, p.${c.other_page}, line ${c.other_line}.`)];
        return `<div class="desk-imported">
            <strong>${escapeHTML(source.doc_id)} · r${source.revision}</strong>
            ${result.state === "unchanged" ? " · Already imported. No new relationships." : ""}
            ${result.state === "imported" ? ` · ${result.added} added · ${issues.length} for review` : ""}
            ${notices.map(n => `<div class="desk-notice">${escapeHTML(n)}</div>`).join("")}
            ${lines.map(row => `<details class="desk-line ${row.issue ? "desk-notice" : ""}">
                <summary>${row.issue ? "Review · " : ""}${escapeHTML(row.summary)}
                <span> · p.${row.page}, line ${escapeHTML(row.line || "?")}</span></summary>
                <code>${escapeHTML(row.excerpt)}</code>${proof(row)}</details>`).join("")}
        </div>`;
    };

    const getJSON = async (url, options) => {
        const response = await fetch(url, options);
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "PDF request failed.");
        return data;
    };

    const mount = (parent) => {
        const panel = document.createElement("section");
        panel.className = "desk-upload";
        panel.innerHTML = `
            <div class="desk-caption">Part evidence · Local workspace</div>
            <label for="desk-files">Add fictional service PDFs</label>
            <div class="desk-note">Select text-based training schedules, up to 5 MiB each. The original corpus stays separate.</div>
            <input id="desk-files" type="file" accept="application/pdf,.pdf" multiple>
            <div class="desk-feedback" role="status"></div>
            <details class="desk-history"><summary>Uploaded documents</summary><div></div></details>`;
        parent.prepend(panel);
        const files = panel.querySelector("input");
        const feedback = panel.querySelector(".desk-feedback");
        const history = panel.querySelector(".desk-history");
        const refresh = async () => {
            try {
                const { documents, showcase } = await getJSON("/parts/uploads");
                if (showcase) {
                    files.hidden = true;
                    panel.querySelector("label").textContent = "Fictional example PDFs";
                    panel.querySelector(".desk-note").textContent = "Read-only showcase. Expand a source to inspect the printed evidence.";
                    history.open = true;
                }
                history.querySelector("summary").textContent = `Uploaded documents (${documents.length})`;
                const list = history.querySelector("div");
                list.replaceChildren();
                for (const doc of documents) {
                    const item = document.createElement("details");
                    const head = document.createElement("summary");
                    const supersedes = doc.supersedes ? ` · supersedes r${doc.supersedes}` : "";
                    head.textContent = `${doc.doc_id} r${doc.revision}${supersedes} · ${doc.effective} · ${doc.edges} relationships · ${doc.issues} for review`;
                    item.append(head);
                    item.addEventListener("toggle", async () => {
                        if (!item.open || item.childElementCount > 1) return;
                        const body = document.createElement("div");
                        item.append(body);
                        try {
                            body.innerHTML = details(await getJSON("/parts/uploads/" + doc.sha256));
                        } catch (err) { body.textContent = err.message; }
                    });
                    list.append(item);
                }
            } catch (err) { history.querySelector("summary").textContent = err.message; }
        };
        files.addEventListener("change", async () => {
            const selected = Array.from(files.files);
            if (!selected.length) return;
            files.disabled = true;
            feedback.replaceChildren();
            for (const file of selected) {
                const row = document.createElement("div");
                row.textContent = "Reading " + file.name;
                feedback.append(row);
                try {
                    const result = await getJSON("/parts/uploads", {
                        method: "POST", headers: { "Content-Type": "application/pdf" }, body: file,
                    });
                    row.innerHTML = details(result);
                } catch (err) { row.textContent = file.name + " · " + err.message; }
            }
            if (last) feedback.append(rerun(last));
            files.value = "";
            files.disabled = false;
            await refresh();
        });
        refresh();
    };

    update();
    return { render, mount, proof, rerun, mode };
};
