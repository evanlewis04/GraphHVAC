/* Evidence comparison is intentionally separate from the answer-generating chat. */
(() => {
    "use strict";
    const byId = (id) => document.getElementById(id);
    const modal = byId("compare-dialog");
    const form = byId("compare-form");
    const input = byId("compare-question");
    const date = byId("compare-asof");
    const mode = byId("compare-mode");
    const output = byId("compare-results");
    const status = byId("compare-status");
    const submit = form.querySelector("button[type=submit]");
    const names = {lexical: "Keyword", hybrid: "Hybrid", graph: "Graph-assisted"};
    const examples = {
        sku: ["What is the rated power for MER-0001-080A?", ""],
        policy: ["What price and payment term apply to MER-0001-080A at Branch 0001 North?", "2026-06-15"],
        stock: ["How many 208/230 V air handlers are available at Branch 0001 North, and what supplier price applies?", "2026-06-15"],
    };
    function make(tag, cls, text) {
        const el = document.createElement(tag);
        if (cls) el.className = cls;
        if (text != null) el.textContent = text;
        return el;
    }
    function showResult(r) {
        const panel = make("article", "compare-card");
        const header = make("div", "compare-card-head");
        header.append(make("h3", "", names[r.mode] || "Retrieval"));
        if (Number.isFinite(r.elapsed_ms)) header.append(make("span", "compare-pill", `${r.elapsed_ms} ms`));
        panel.append(header);
        if (r.label) panel.append(make("p", "compare-method", r.label));
        if (r.status === "error") {
            panel.append(make("p", "compare-empty", r.message));
            return panel;
        }
        if (!r.hits?.length) {
            panel.append(make("p", "compare-empty", "No matching evidence surfaced. Try a part number, a more specific question, or a different date."));
            return panel;
        }
        panel.append(make("p", "compare-count", `${r.hits.length} retrieved excerpt${r.hits.length === 1 ? "" : "s"}`));
        const list = make("ol", "compare-evidence");
        for (const hit of r.hits) {
            const row = make("li", "compare-hit");
            const meta = make("div", "compare-hit-meta");
            const page = hit.page_range?.[0];
            const through = hit.page_range?.[1];
            const label = hit.source_id + (page > 0 ? ` · p. ${page}${through !== page ? "–" + through : ""}` : "");
            if (/^\/compare\/source\/M-[0-9]+-(CAT|AGR|AMD|DRF|INV|SOP)\?sha=[a-f0-9]{64}#page=[1-9][0-9]*$/.test(hit.pdf_url || "")) {
                const a = make("a", "", label);
                a.href = hit.pdf_url;
                a.target = "_blank";
                a.rel = "noopener";
                meta.append(a);
            } else {
                meta.append(make("span", "", label));
            }
            if (hit.relationship) meta.append(make("span", "compare-pill compare-edge", hit.relationship));
            row.append(meta, make("p", "compare-excerpt", hit.excerpt));
            list.append(row);
        }
        panel.append(list);
        return panel;
    }
    const benchmark = byId("compare-benchmark");
    let benchmarkLoaded = false;
    benchmark.addEventListener("toggle", async () => {
        if (!benchmark.open || benchmarkLoaded) return;
        benchmarkLoaded = true;
        const body = byId("compare-benchmark-body");
        try {
            const response = await fetch("/compare-benchmark.json");
            if (!response.ok) throw new Error("No benchmark has been published with this build.");
            const report = await response.json();
            const keys = Object.keys(names);
            const first = report.modes.lexical;
            const text = make("p", "", `${report.n_cases} questions · ${report.corpus_documents} synthetic PDFs · top ${report.k} chunks. ${report.case_origin}.`);
            const table = make("table", "compare-benchmark-table");
            const head = make("thead"); const header = make("tr");
            for (const value of ["Question type", ...keys.map((key) => names[key])]) {
                const th = make("th", "", value); th.scope = "col"; header.append(th);
            }
            head.append(header); table.append(head);
            const tbody = make("tbody");
            const add = (name, lookup) => {
                const row = make("tr");
                const label = make("th", "", name); label.scope = "row"; row.append(label);
                for (const key of keys) {
                    const cell = lookup(report.modes[key]);
                    const n = cell?.n_answerable || 0;
                    const score = cell?.all_pages_answerable_rate;
                    row.append(make("td", "", n && Number.isFinite(score) ? `${Math.round(score * n)}/${n}` : "Not scored"));
                }
                tbody.append(row);
            };
            add("All answerable questions", (m) => m.overall);
            for (const type of Object.keys(first.slices)) {
                add(type.replaceAll("-", " "), (m) => m.slices[type]);
            }
            table.append(tbody);
            const wrap = make("div", "compare-benchmark-scroll"); wrap.append(table);
            const latency = keys.map((key) => {
                const ms = report.modes[key].overall.latency_p95_ms;
                return Number.isFinite(ms) ? `${names[key]} ${ms.toFixed(2)} ms` : names[key] + " unavailable";
            });
            const foot = make("p", "", `Counts show questions that retrieved every required evidence page. Warm retrieval p95: ${latency.join(" · ")}. Small synthetic sample, not answer quality or a production latency promise.`);
            body.replaceChildren(text, wrap, foot);
        } catch (error) {
            body.textContent = "Benchmark unavailable in this build.";
            benchmarkLoaded = false;
        }
    });
    let active;
    byId("open-compare").addEventListener("click", () => {
        const draft = byId("question").value.trim();
        if (!input.value && draft) input.value = draft.slice(0, 800);
        modal.showModal();
        input.focus();
    });
    if (new URLSearchParams(location.search).get("compare") === "1") byId("open-compare").click();
    byId("close-compare").addEventListener("click", () => modal.close());
    modal.addEventListener("close", () => {
        active?.abort();
        byId("open-compare").focus();
    });
    for (const button of modal.querySelectorAll("[data-example]")) {
        button.addEventListener("click", () => {
            [input.value, date.value] = examples[button.dataset.example];
            input.focus();
        });
    }
    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        const question = input.value.trim();
        if (!question || active) return;
        const controller = new AbortController();
        active = controller;
        output.replaceChildren();
        output.setAttribute("aria-busy", "true");
        submit.disabled = true;
        status.textContent = "Retrieving evidence…";
        try {
            const res = await fetch("/compare", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({question, mode: mode.value, as_of: date.value || null}),
                signal: controller.signal,
            });
            if (!res.ok) {
                const err = await res.json().catch(() => ({}));
                throw new Error(res.status === 429 ? "Too many comparisons. Try again later."
                    : (res.status === 503 && typeof err.detail === "string" ? err.detail
                        : "Comparison is unavailable. Try again."));
            }
            const data = await res.json();
            output.replaceChildren(...data.results.map(showResult));
            const n = data.results.filter((item) => item.status !== "error").length;
            status.textContent = `${n}/${data.results.length} modes ran · ${data.as_of ? "As of " + data.as_of : "No date filter"} · Index ${data.index_generation} · Run ${data.run_id} · Evidence only, not an answer`;
        } catch (error) {
            status.textContent = controller.signal.aborted ? "Comparison canceled." : error.message;
        } finally {
            active = null;
            submit.disabled = false;
            output.setAttribute("aria-busy", "false");
        }
    });
})();
