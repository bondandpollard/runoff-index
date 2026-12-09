// index-engine.js
// Bond and Pollard Ltd
// 09/12/2026  0.01  IAB  JavaScript port of the accepted C++ index engine.
// No DOM, filesystem or network dependencies.
(function (root) {
    "use strict";

    const DEFAULT_LAYOUT = Object.freeze({
        columns: 0, width: 40, gap: 4, indent: 4,
        pageLength: 0, startPage: 1, pageNumbers: false
    });

    function upperAscii(text) {
        return text.replace(/[a-z]/g, c => c.toUpperCase());
    }

    // Unicode scalar order agrees with C++ byte order for valid UTF-8.
    function compareText(a, b) {
        const left = Array.from(a);
        const right = Array.from(b);
        for (let i = 0; i < Math.min(left.length, right.length); ++i) {
            const difference = left[i].codePointAt(0) - right[i].codePointAt(0);
            if (difference !== 0) return difference;
        }
        return left.length - right.length;
    }

    function compareTerms(a, b) {
        return compareText(upperAscii(a), upperAscii(b)) || compareText(a, b);
    }

    function readRecord(line, index) {
        let end = line.length;
        while (end > 0 && " \t\r".includes(line[end - 1])) --end;
        if (end === 0) throw new Error("empty record");

        let separator = end - 1;
        while (separator >= 0 && !" \t".includes(line[separator])) --separator;
        if (separator < 0) throw new Error("expected a term and a page number");

        let termStart = 0;
        while (termStart < separator && " \t".includes(line[termStart])) ++termStart;
        let termEnd = separator;
        while (termEnd > termStart && " \t".includes(line[termEnd - 1])) --termEnd;
        if (termEnd <= termStart) throw new Error("missing index term");
        const term = line.slice(termStart, termEnd);
        if (/[\x00-\x1f\x7f]/.test(term))
            throw new Error("control character in index term");

        const digits = line.slice(separator + 1, end);
        const page = Number(digits);
        if (!digits || /[^0-9]/.test(digits) ||
            !Number.isInteger(page) || page <= 0 || page > 2147483647)
            throw new Error("invalid positive integer page number");

        if (!index.has(term)) index.set(term, new Set());
        index.get(term).add(page);
    }

    function readIndex(input) {
        if (typeof input !== "string") throw new TypeError("input must be text");
        const index = new Map();
        const lines = input.split("\n");
        // A terminal newline is not an additional record, as with getline.
        if (lines[lines.length - 1] === "") lines.pop();
        for (let i = 0; i < lines.length; ++i) {
            try {
                readRecord(lines[i], index);
            } catch (error) {
                throw new Error(`line ${i + 1}: ${error.message}`);
            }
        }
        return index;
    }

    function formatSequence(first, last) {
        if (last - first === 1) return `${first}, ${last}`;
        if (last - first >= 2) return `${first} - ${last}`;
        return String(first);
    }

    function formatReferences(pages) {
        const ordered = Array.from(pages).sort((a, b) => a - b);
        if (!ordered.length) return "";
        const sequences = [];
        let first = ordered[0];
        let last = first;
        for (let i = 1; i < ordered.length; ++i) {
            if (ordered[i] - last === 1) last = ordered[i];
            else {
                sequences.push(formatSequence(first, last));
                first = last = ordered[i];
            }
        }
        sequences.push(formatSequence(first, last));
        return sequences.join(", ");
    }

    function validateLayout(options) {
        if (!options || typeof options !== "object" || Array.isArray(options))
            throw new Error("layout options must be an object");
        for (const name of Object.keys(options)) {
            if (!Object.prototype.hasOwnProperty.call(DEFAULT_LAYOUT, name))
                throw new Error(`unknown layout option: ${name}`);
        }
        const layout = { ...DEFAULT_LAYOUT, ...options };
        function integer(name, min, max) {
            const value = layout[name];
            if (!Number.isInteger(value) || value < min || value > max)
                throw new Error(`${name} must be an integer from ${min} to ${max}`);
        }
        integer("columns", 0, 2);
        integer("width", 8, 1000);
        integer("gap", 1, 1000);
        integer("indent", 0, 999);
        integer("pageLength", 0, 1000);
        integer("startPage", 1, 99999999);
        if (layout.pageLength === 1) throw new Error("pageLength must be 0 or at least 2");
        if (typeof layout.pageNumbers !== "boolean")
            throw new Error("pageNumbers must be a boolean");
        if (layout.columns === 0 && Object.keys(DEFAULT_LAYOUT).some(name =>
            name !== "columns" && layout[name] !== DEFAULT_LAYOUT[name]))
            throw new Error("layout options require one or two columns");
        if (layout.indent >= layout.width)
            throw new Error("indent must be less than column width");
        if (layout.pageNumbers && layout.pageLength === 0)
            throw new Error("pageNumbers requires pageLength");
        if (layout.startPage !== 1 && !layout.pageNumbers)
            throw new Error("startPage requires pageNumbers");
        return layout;
    }

    function textWidth(text) {
        return Array.from(text).length;
    }

    function wrapEntry(text, layout) {
        const chars = Array.from(text);
        const lines = [];
        let start = 0;
        while (start < chars.length) {
            const indent = lines.length ? layout.indent : 0;
            let end = Math.min(start + layout.width - indent, chars.length);
            if (end < chars.length) {
                // Search backwards for a space, including the boundary itself.
                let space = end;
                while (space > start && chars[space] !== " ") --space;
                if (space > start) end = space;
            }
            let trimmedEnd = end;
            while (trimmedEnd > start && chars[trimmedEnd - 1] === " ") --trimmedEnd;
            lines.push(" ".repeat(indent) + chars.slice(start, trimmedEnd).join(""));
            start = end;
            while (start < chars.length && chars[start] === " ") ++start;
        }
        return lines;
    }

    function writeColumns(output, lines, first, split, end, layout) {
        const leftCount = split - first;
        const rightCount = end - split;
        for (let row = 0; row < Math.max(leftCount, rightCount); ++row) {
            const left = row < leftCount ? lines[first + row] : "";
            if (row < rightCount) {
                const padding = layout.width + layout.gap - textWidth(left);
                output.push(left + " ".repeat(padding) + lines[split + row] + "\n");
            } else output.push(left + "\n");
        }
    }

    // First entry boundary strictly greater than value (upper_bound in C++).
    function upperBound(boundaries, value) {
        let first = 0;
        let last = boundaries.length;
        while (first < last) {
            const middle = first + Math.floor((last - first) / 2);
            if (boundaries[middle] <= value) first = middle + 1;
            else last = middle;
        }
        return first;
    }

    function columnLimit(entryEnds, first, capacity, total) {
        const limit = Math.min(first + capacity, total);
        const boundary = upperBound(entryEnds, limit);
        if (boundary > 0 && entryEnds[boundary - 1] > first)
            return entryEnds[boundary - 1];
        return limit;
    }

    // Prefer an entry boundary nearest half, with the later split winning ties.
    function finalSplit(entryEnds, first, end, capacity, split) {
        let bestDifference = end - first;
        for (let i = upperBound(entryEnds, first);
             i < entryEnds.length && entryEnds[i] < end; ++i) {
            const left = entryEnds[i] - first;
            const right = end - entryEnds[i];
            if (left > capacity || right > capacity) continue;
            const difference = Math.abs(left - right);
            if (difference <= bestDifference) {
                bestDifference = difference;
                split = entryEnds[i];
            }
        }
        return split;
    }

    function writePaginatedIndex(output, lines, entryEnds, layout) {
        const capacity = layout.pageLength - (layout.pageNumbers ? 1 : 0);
        const totalWidth = layout.columns === 2 ? 2 * layout.width + layout.gap : layout.width;
        let first = 0;
        let page = layout.startPage;
        while (first < lines.length) {
            let split = columnLimit(entryEnds, first, capacity, lines.length);
            let end = split;
            if (layout.columns === 2) {
                if (split < lines.length)
                    end = columnLimit(entryEnds, split, capacity, lines.length);
                if (end === lines.length)
                    split = finalSplit(entryEnds, first, end, capacity, split);
            }
            if (first !== 0) output.push("\f\n");
            writeColumns(output, lines, first, split, end, layout);
            if (layout.pageNumbers) {
                const rows = Math.max(split - first, end - split);
                const number = String(page);
                const padding = Math.max(0, Math.floor((totalWidth - number.length) / 2));
                output.push("\n".repeat(capacity - rows), " ".repeat(padding), number, "\n");
            }
            first = end;
            ++page;
        }
    }

    function writeFormattedIndex(entries, layout) {
        const lines = [];
        const entryEnds = [];
        const output = [];
        for (const entry of entries) {
            for (const line of wrapEntry(entry, layout)) lines.push(line);
            entryEnds.push(lines.length);
        }
        if (layout.pageLength > 0) {
            writePaginatedIndex(output, lines, entryEnds, layout);
        } else {
            let split = lines.length;
            if (layout.columns === 2 && entryEnds.length > 1)
                split = finalSplit(entryEnds, 0, lines.length, lines.length, split);
            writeColumns(output, lines, 0, split, lines.length, layout);
        }
        return output.join("");
    }

    // Public interface: plain input text and layout options in, output text out.
    // No output is returned if any input record or layout option is invalid.
    function generate(input, options = {}) {
        const layout = validateLayout(options);
        const index = readIndex(input);
        const entries = Array.from(index.keys()).sort(compareTerms).map(term =>
            term + " " + formatReferences(index.get(term)));
        if (layout.columns === 0) return entries.length ? entries.join("\n") + "\n" : "";
        return writeFormattedIndex(entries, layout);
    }

    const api = Object.freeze({ generate, DEFAULT_LAYOUT });
    if (typeof module === "object" && module.exports) module.exports = api;
    else root.IndexEngine = api;
})(globalThis);
