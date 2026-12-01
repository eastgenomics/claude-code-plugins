# Design diagrams

Read this when a Design section needs diagrams (it should whenever a process or concept is not obvious to a reader who
doesn't know the tool). Mermaid flowcharts and image figures do different jobs; most pages need both.

| Use | For | Why |
|---|---|---|
| **Mermaid flowchart** (HTML_DIALECT.md → Mermaid flowcharts) | Processes and workflows: pipeline steps, checks and failure branches, where the tool sits in a larger workflow, cause-and-effect chains | Editable on the page, renders natively, diffs as text |
| **PNG figure** (SVG made with a script, converted to PNG, attached to the page) | Anything laid out on a coordinate system or with drawn data: read alignments, genomic positions, before/after of a transformation | Mermaid can't position things to scale |

## Typical set for a data-transforming tool

1. *Why it matters*: a concept figure (for example overlapping reads at a SNP) plus a flowchart of the consequence chain.
2. *What the tool does*: a flowchart of the steps (with checks and the failure branch) plus a before/after figure with real
   values taken from the validation (positions, CIGARs).
3. *Effect downstream*: a figure of the same data after the transformation, plus a flowchart showing which later steps
   receive the changed data and which don't (and whether the tool is already part of the production workflow).

Rules:
- **Use real values from the evidence** wherever a figure shows numbers (a pair from the actual test, not an invented one).
  Mark a schematic as schematic in the caption and in the figure.
- **A design figure illustrates the mechanism; it is never the pass criterion** (writing-for-approvers.md rule 6). It may use
  real values from a test to make the picture concrete, but the pass/fail judgement stays in the tests.
- Put a one-sentence plain-words introduction above each diagram and a numbered caption (`Figure 1. ...`) under each figure.
- Keep Mermaid labels single-line (`<br/>` for breaks) and the number of nodes small.

## Making figures

Write a small script (plain Python is enough) that writes SVG from the real values, then convert and check:

```
python3 make_figures.py
inkscape fig.svg --export-type=png --export-dpi=192 -o fig.png
```

(Inkscape must be installed; any SVG-to-PNG converter that keeps fonts works.) Then **look at every PNG** (read the image
file) before uploading: in the first real use, labels overlapped, text ran off the right edge and a data row was drawn over
its label. Fix and regenerate until clean. Keep to one palette across a page's figures and one sans-serif font
(e.g. DejaVu Sans).

## Putting them on the page

1. Upload each PNG as an attachment (HTML_DIALECT.md → Images and Attachments). Controlled pages get attachments only when the user asks: a request for a Design section with figures is that go-ahead; otherwise ask once before uploading.
2. Build one HTML string with the headings, intro sentences, Mermaid blocks and figures in order, and insert it with one
   `insertNodeAfter` on the parent heading's `data-local-id` from the draft (`dryRun` first) — a single call can carry many
   sibling nodes (update.md → Granular edit patterns). On a newly created dev-doc whose Design text is already in place
   (dev-doc.md → Step 3), insert only each diagram after its intro sentence instead.
3. Mermaid macros: `guestParams.index` is the 0-based position of the macro's source among **all** code blocks on the page.
   Put Mermaid sections before any other code block, or renumber; then run the index check (HTML_DIALECT.md → Mermaid
   flowcharts → Gotchas).
4. Confluence converts a percentage image width to pixels (100% became 680 px). Look at the page; if text in a figure is
   too small, widen it (`data-layout="wide"`) or enlarge the text in the figure.
5. After publishing, verify both copies (update.md → Step 4).
