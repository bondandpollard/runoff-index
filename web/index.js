// index.js — Bond and Pollard Ltd
// 09/12/2026  0.01  IAB  Browser interface for the tested index engine.
(function () {
    "use strict";
    const byId = id => document.getElementById(id);
    const records = byId("records");
    const report = byId("report");
    const message = byId("message");
    const status = byId("report-status");
    const loadStatus = byId("load-status");
    const loadInput = byId("load-input");
    const download = byId("download");
    const print = byId("print");
    const layoutIds = ["columns", "width", "gap", "indent", "paginate",
        "page-length", "page-numbers", "start-page"];
    const sample = ["METHOD 9", "INTRODUCTION 3", "METHOD 4", "RESULTS 12",
        "INTRODUCTION 1", "METHOD 5", "RESULTS 13", "INTRODUCTION 2",
        "METHOD 4", "METHOD 6", "RESULTS 18", "APPENDIX A 21"].join("\n") + "\n";
    let generated = null;
    let loadVersion = 0;

    function showError(error) {
        message.textContent = error.message || String(error);
        message.hidden = false;
    }

    function invalidate() {
        generated = null;
        report.replaceChildren();
        report.hidden = true;
        download.disabled = true;
        print.disabled = true;
        message.hidden = true;
        message.textContent = "";
        status.textContent = "No index generated.";
    }

    function updateControls() {
        const formatted = byId("columns").value !== "0";
        const paginated = formatted && byId("paginate").checked;
        byId("width").disabled = !formatted;
        byId("gap").disabled = byId("columns").value !== "2";
        byId("indent").disabled = !formatted;
        byId("paginate").disabled = !formatted;
        byId("page-length").disabled = !paginated;
        byId("page-numbers").disabled = !paginated;
        byId("start-page").disabled = !paginated || !byId("page-numbers").checked;
    }

    function number(id) {
        const field = byId(id);
        if (!field.value || !field.checkValidity())
            throw new Error(`Invalid ${field.labels[0].textContent.trim().toLowerCase()}.`);
        return field.valueAsNumber;
    }

    function readLayout() {
        const columns = Number(byId("columns").value);
        if (columns === 0) return {};
        const layout = { columns, width: number("width"), indent: number("indent") };
        if (columns === 2) layout.gap = number("gap");
        if (byId("paginate").checked) {
            layout.pageLength = number("page-length");
            layout.pageNumbers = byId("page-numbers").checked;
            if (layout.pageNumbers) layout.startPage = number("start-page");
        }
        return layout;
    }

    function replaceInput(text, description) {
        ++loadVersion;
        loadInput.value = "";
        byId("generate").disabled = false;
        records.value = text;
        invalidate();
        loadStatus.textContent = description;
    }

    byId("clear-input").addEventListener("click", () => replaceInput("", "Records cleared."));
    byId("sample-input").addEventListener("click", () => replaceInput(sample, "Sample loaded."));
    records.addEventListener("input", () => {
        ++loadVersion;
        loadInput.value = "";
        byId("generate").disabled = false;
        loadStatus.textContent = "";
        invalidate();
    });
    loadInput.addEventListener("change", async () => {
        const file = loadInput.files[0];
        if (!file) return;
        const version = ++loadVersion;
        invalidate();
        loadStatus.textContent = "Reading file…";
        byId("generate").disabled = true;
        try {
            const bytes = await file.arrayBuffer();
            const text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
            if (version === loadVersion) replaceInput(text, `Loaded ${file.name}.`);
        } catch (error) {
            if (version === loadVersion) {
                loadStatus.textContent = "File not loaded; existing records retained.";
                showError(new Error("Unable to read the selected UTF-8 text file."));
            }
        } finally {
            // A newer file read must remain protected from generation.
            if (version === loadVersion)
                byId("generate").disabled = false;
        }
    });
    for (const id of layoutIds) byId(id).addEventListener("input", () => {
        updateControls();
        invalidate();
    });

    byId("generate").addEventListener("click", () => {
        invalidate();
        try {
            const output = IndexEngine.generate(records.value, readLayout());
            const pages = output ? output.split("\f\n") : [];
            for (const text of pages) {
                const page = document.createElement("div");
                page.className = "report-page";
                const pre = document.createElement("pre");
                pre.textContent = text;
                page.append(pre);
                report.append(page);
            }
            generated = output;
            report.hidden = pages.length === 0;
            download.disabled = false;
            print.disabled = pages.length === 0;
            status.textContent = pages.length === 0 ? "Empty index generated." :
                (byId("columns").value !== "0" && byId("paginate").checked ?
                    `Index generated — ${pages.length} logical page${pages.length === 1 ? "" : "s"}.` : "Index generated.");
        } catch (error) { showError(error); }
    });
    download.addEventListener("click", () => {
        if (generated === null) return;
        const filename = byId("output-filename").value.trim() || "index.txt";
        const url = URL.createObjectURL(new Blob([generated], { type: "text/plain;charset=utf-8" }));
        const link = document.createElement("a");
        link.href = url;
        link.download = filename;
        document.body.append(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
    print.addEventListener("click", () => { if (generated) window.print(); });
    updateControls();
})();
