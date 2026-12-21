// Local browser regression. No live model requests, customer data or persistent profile.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const [base, folder] = process.argv.slice(2);
assert.match(base, /^http:\/\/127\.0\.0\.1:\d+$/);
const output = path.resolve(".graph-local", "browser");
fs.mkdirSync(output, {recursive: true});

async function run() {
    const browser = await chromium.launch({
        channel: process.env.PARTS_BROWSER || "chrome",
        headless: true,
    });
    try {
        const page = await browser.newPage({viewport: {width: 1200, height: 880}});
        const errors = [];
        const requests = [];
        page.setDefaultTimeout(12000);
        page.on("pageerror", err => errors.push(err.message));
        await page.route("**/*", route => {
            const req = route.request();
            if (new URL(req.url()).origin !== base) return route.abort();
            if (req.url().endsWith("/chat/stream")) {
                const body = req.postDataJSON();
                requests.push(body);
                if (!body.mode) return route.abort();
            }
            return route.continue();
        });
        const screenshot = name => page.screenshot({path: path.join(output, name + ".png"), animations: "disabled"});
        const upload = async (subdir, expected) => {
            await page.locator("#parts-upload").click();
            const loc = path.join(folder, subdir);
            const files = fs.readdirSync(loc).filter(n => n.endsWith(".pdf")).map(n => path.join(loc, n));
            await page.locator("#desk-files").waitFor();
            assert.ok(await page.locator("#admin-body .admin-table tbody tr").count() > 0,
                "The original source list must remain available beside uploads.");
            await page.locator("#desk-files").setInputFiles(files);
            await page.locator(".desk-feedback").getByText(expected).first().waitFor();
            await page.locator("#desk-files:enabled").waitFor();
            assert.equal(await page.locator(".desk-imported").count(), files.length);
        };
        const last = page.locator(".msg-assistant").last();
        const send = async (expected, action) => {
            const count = await page.locator(".desk-result").count();
            await action();
            await page.locator(".desk-result").nth(count).waitFor();
            assert.match(await last.locator(".desk-outcome").innerText(), expected);
            await page.locator("#send-button:enabled").waitFor();
        };
        await page.goto(base);
        assert.equal(await page.locator("#chat-mode").inputValue(), "agent");
        assert.equal(await page.locator(".suggested-card").count(), 6);
        assert.ok(await page.locator("#open-about").isVisible());
        assert.equal(await page.locator("#parts-tools").isVisible(), false);
        await screenshot("standard");
        await page.selectOption("#chat-mode", "parts_graph");
        await upload("1-start", /Reference only/);
        await page.locator("#admin-close").click();
        await page.locator("#parts-example").click();
        await page.waitForFunction(() => document.querySelector("#question").value.includes("SV-170"));
        await send(/Needs review/, () => page.locator("#send-button").click());
        assert.equal(await last.locator(".cite-card").count(), 1);
        assert.match(await last.locator(".cite-card").textContent(), /Reference only/);
        await screenshot("before");
        await upload("2-upload", /2 added.*1 for review/);
        assert.match(await page.locator(".desk-feedback").innerText(), /SV-170R replaces SV-170/);
        await screenshot("upload");
        await send(/SV-170R via NORTHWAY/, () => page.locator(".desk-feedback .desk-rerun").click());
        assert.equal(requests[0].question, requests[1].question);
        assert.match(await last.locator(".desk-delta").innerText(), /SKYVALE-SB r1, p.2/);
        assert.equal(await last.locator(".cite-card").count(), 4);
        await screenshot("after");
        await last.locator(".desk-graph summary").click();
        assert.equal(await last.locator(".desk-edge").count(), 4);
        await last.locator(".desk-result").scrollIntoViewIfNeeded();
        await screenshot("graph");
        await last.locator(".desk-graph summary").click();
        await last.locator(".cite-ref").first().click();
        await last.locator(".cite-open-source").first().click();
        const pageText = last.locator(".cite-card-expand").first();
        await pageText.waitFor();
        assert.match(await pageText.innerText(), /SV-170\s+SV-170R\s+YES/);
        assert.match(await pageText.innerText(), /Page 2 of 2/);
        await screenshot("citation");
        await last.locator(".show-sources").click();
        await page.locator("#sources-body").getByText("parts_evidence").waitFor();
        await page.locator("#sources-close").click();
        await page.setViewportSize({width: 390, height: 844});
        await last.locator(".desk-citations > summary").click();
        await last.locator(".desk-result").scrollIntoViewIfNeeded();
        await screenshot("mobile");
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
            "Page should not scroll horizontally at mobile width.");
        assert.ok(await page.locator(".desk-result").last().evaluate(el => el.scrollWidth <= el.clientWidth+1));
        await page.setViewportSize({width: 1200, height: 880});
        await page.locator("#question").fill(requests[0].question.replace("2026-07-14","2026-07-15"));
        await send(/Needs review/, () => page.locator("#send-button").click());
        await last.locator(".desk-graph summary").click();
        assert.match(await last.locator(".desk-graph").innerText(), /Expired 2026-07-14/);
        await upload("2-upload", /Already imported/);
        await page.locator("#admin-close").click();
        await page.selectOption("#chat-mode", "parts_hybrid");
        await page.locator("#parts-example").click();
        await page.waitForFunction(() => document.querySelector("#question").value.includes("SV-170"));
        await send(/SV-170R via NORTHWAY/, () => page.locator("#question").press("Enter"));
        assert.equal(requests.at(-1).mode,"parts_hybrid");
        assert.match(await last.locator(".desk-notice").innerText(), /Comparison only/);
        await upload("3-revise", /Supersedes revision/);
        await send(/Route blocked/, () => page.locator(".desk-feedback .desk-rerun").click());
        await page.reload();
        assert.equal(await page.locator("#chat-mode").inputValue(), "agent");
        assert.deepEqual(errors, []);
        console.log("Browser passed. Standard default, four-file import, review, unseen PDF, rerun, citations, audit, mobile, repeat, hybrid and revision.");
        console.log("Screenshots in " + output);
    } finally {
        await browser.close();
    }
}
run().catch(err => {console.error(err); process.exitCode = 1;});
