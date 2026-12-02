# Writing for the approver (applies to the whole document)

> The writing standard for dev-docs and resource-docs. The approved Development Manual remains the authority on process; where the two differ, follow the manual.

Read this before writing or rewriting **any** prose, table or diagram in a controlled document, and apply it to **every part
of a dev-doc** without exception: the Page Properties table, Summary, Overall Outcome, linked documentation, Design, Changes,
PRs, Test setup, the General and Acceptance tables, the test summary table, every test heading and every part of every test
(Strategy, Expected Outcome, Provenance, Test Output, Evidence, Outcome panel), figure and diagram captions, and the
explanatory text under tables. It applies equally to a new page (`create dev-doc`) and to any later edit that adds or changes
text (`update`) — see update.md → When the update adds or changes text. It also applies to resource-docs — see *Resource-docs* below for which parts carry over; policy-docs follow their own wording but the reader is the same. Only a pure
status or sign-off change (lozenge, Approved by, date) is exempt.

**Source material is not page text.** A README, `docs/*.md` file, PR description or commit message is written for developers.
Use it for facts, then rewrite it for the approver (rules 1 to 12). Never paste it into the page.

## The reader

The approver is a **technically capable senior clinical bioinformatician who does not know this tool, its code, or the
specific domain it serves**. They sign off that the work is validated. They will not read the repository, and they cannot
ask the author what a term means. The report must therefore give a **high-level, self-contained view of the work**, and
every statement must be something the reader can check on the page. Detail that a re-runner needs lives in *Test setup*,
*Provenance of Results* and *Evidence*, not in the narrative.

## Rules (all sections)

1. **Explain niche, novel or domain-specific concepts at first use**, in a clause or one short sentence. Typical cases:
   file formats and index files (BAM, bgzip, `.fai`, `.gzi`), alignment notation (CIGAR, soft clip, flagstat, primary read),
   packaging terms (Docker image, tag, provenance), sample types (UMI and non-UMI, WGS, dilution series, germline normal), and
   what each named tool in a pipeline does, one clause per tool (for example, in a CNV workflow: AMBER: allele fractions;
   COBALT: read depth; PURPLE: combines them into purity and copy number). If an
   earlier section already explains a concept, use it consistently; do not define it differently later, and do not use a
   term in an earlier section than the one that explains it.
2. **Say why each section and each test exists**: the question it answers, usually what the previous part could not show.
3. **Make setups concrete**: what is known or fixed, what is varied (bullets for several cases; one thing wrong per negative
   test), and how the result is checked.
4. **Report observable results with values**, not mechanisms or approvals: "20 bases from each read (CIGARs 80M20S and
   20S80M)", "56.5–62.4% of reads (median 58.4%)", "the job fails, the log has an `ERROR:` line naming the problem, and no
   output files". Avoid "as expected", "works correctly", "same as before".
5. **Keep mechanics out of the narrative**: commands, file and job IDs, commit hashes, internal script and folder names
   belong in Test setup, *Provenance of Results* and *Evidence*. A code identifier may appear in `code` style in brackets when
   the reader needs it to follow the evidence (an input name such as `output_prefix`), with a plain-words gloss on first use.
6. **No circular validation.** Never judge a result against the analysis that motivated the work, and never use "matches the
   preliminary analysis" as a pass criterion. State an independent criterion. Earlier work may be cited as background (why the
   thing exists, where inputs came from) and labelled as background.
7. **Measured and expected numbers are different things.** Give measured results as the observed range with a median or count
   ("56.5–62.4%, median 58.4%"); give an expected or background figure once, labelled ("about 62%, as expected for short
   fragments"). Do not quote one rounded figure for both. Where the same quantity appears in several sections (Summary, Design,
   Test Output, Overall Outcome), make it consistent or say why it differs.
8. **Every claim must be backed by something on the page.** Before writing "no X was observed" or "all Y pass", find the test
   or table that shows it. If the page does not show it, either say so ("was not specifically checked") or add the check.
9. **Be honest about scope.** State what a test does not show in one sentence ("aggregate checks on real data; exactness is
   shown in T2"), what is not yet done (not yet in the production workflow; integration testing still to do), and what kind of
   validation this is (technical, not clinical).
10. **Label tests correctly.** Only tests that support an acceptance criterion carry "(acceptance criterion N)". Operational
    tests (run time, cost) are labelled as such and have no pass/fail threshold unless one was set. They still need their
    terms and table columns explained.
11. **Name things once.** If job or folder names carry an old numbering (T4a for T3a), say so where they appear. Use the same
    test names in headings, tables and cross-references.
12. **Short sentences, plain words, British spelling.** Numbers with units and ranges. One idea per bullet. No filler.

## What each section is for

| Section | Purpose and how to write it |
|---|---|
| **Page Properties table** | Status lozenge, Jira link, Driver, Navigator, Approved by. Names and links only. Leave Navigator (and, on a header that has one, the approval date) as the template placeholders until sign-off. |
| **Summary** | Four short parts in this order: *What it is* (one or two sentences, with the key action defined); *Why it is needed* (the problem in plain terms, the tools involved explained, the evidence link labelled as background); *What this report covers* (the tests in one sentence each, what it does not cover, what kind of validation this is, what is not yet done); *Points to note* (the real caveats, each with a number and a test reference). Write it last. |
| **Overall Outcome** | A green or red panel: **Technical validation: PASS/FAIL** (lozenge), one paragraph giving each acceptance result with its key value and test reference, and a **Recommendation** (approve for what use, accepting which costs) plus **Still to do**. The recommendation is the author's judgement: flag it for the author to confirm. |
| **Useful linked documentation** | One row per document: what it is, then the link, then one plain comment saying what the reader will find there. Label background material as background. |
| **Design** | Why it matters, what the tool does, what happens downstream, each with a diagram where a process or concept is not obvious (see [design-diagrams.md](design-diagrams.md)). Define every concept the tests rely on (for example soft-clipping and CIGAR before any figure uses them). |
| **Changes** | For a first release, the inputs, outputs, runtime and limitations in a short list. Gloss technical items briefly. **Limitations must match the tests**: say what was and was not checked. |
| **PRs** | Link, one line on what it contains, follow-up issues with a few words each. |
| **Test summary table** (top of Testing) | One row per test: the test's name (the same wording as its heading and the Acceptance table), a plain-words statement of what it shows, and a PASS/FAIL lozenge (an operational test with no pass threshold has none; its row says "Operational (no pass threshold)"). No job names, internal codes or old numbering (the `Tn` from the heading is fine). |
| **Test headings** | `Tn — <what the test shows>` in plain words, with "(acceptance criterion N)" only if it supports a criterion. Not a job name, command or file name. |
| **Figures, diagrams and captions** | A one-sentence plain-words introduction above each; a numbered caption below that says what to look at and whether it is schematic or real data. Define every concept in it before it appears. |
| **Test setup** (also called technical validation setup) | Identification (project, app, versions, image) **and reproducibility rows**: where the scripts and evidence are and what "analysis repo `<hash>`" means; tool versions; projects that must be kept. |
| **General testing table** | One row per level (unit, static analysis, regression, integration, operational): what it shows in plain words, how and where (with links and where the evidence is saved, never a reference to a test that no longer exists), and the outcome. |
| **Acceptance table** | Each criterion as an observable statement; the tests that show it; the outcome. Every named test must exist. |
| **Each test (Tn)** | Strategy (why, known, varied, checked; terms explained) and Expected Outcome (observable, with values). *Provenance of Results* (job links, literal commands, input origin). *Test Output*: the observed results with values as a short list, then one sentence saying how to read the table. *Evidence*: one sentence saying what the evidence files are, then one bullet per thing shown, each stating the conclusion and the value. *Test Outcome*: PASS/FAIL lozenge and a one-sentence panel that states the conclusion and its scope. |
| **Operational test (for example run time and cost)** | Explain every term the table uses (the tools, the workflow, what "delay" is measured against), say how run time and cost are computed, and give the range and median. |

## Resource-docs

A resource-doc has its own sections (Controlled file summary table, Overall Outcome, Provenance, Testing) and none of the
dev-doc's Design, Changes, Test setup, General/Acceptance tables or per-test Evidence. What carries over:
- **Rules 1–12** apply to every part of it.
- **Overall Outcome:** fit for purpose or not, for what use, with the key values and test references.
- **Provenance:** the reproducibility checklist in `dev-doc.md` (literal commands, project-qualified IDs, inputs and their
  origin, tool versions, what must be kept).
- **Testing:** each test's Strategy, Expected Outcome and Test Output follow the rules (values, not "as expected").
- **Audit:** only the items that apply — terms at first use, every claim backed on the page, numbers consistent, test names
  consistent between the summary table and the headings, every test has its outcome lozenge (except operational tests with no pass threshold), no placeholders in commands (except
  those deliberately left for documented unfinished work).
  Walk the resource-doc's own sections in order; don't add dev-doc sections it doesn't have.

## Order of writing

1. Design (concepts and diagrams). 2. Test setup and each test (strategy and expected outcome first, then results, evidence,
outcome). 3. Changes, tables (General, Acceptance). 4. **Summary and Overall Outcome last**, from the finished tests.
5. Run the whole-document audit (below) and fix what it finds.

## Worked examples (eggd_fgbio v1.0.0 — examples only)

These come from one real dev-doc. They show the level of explanation expected; the domain detail (read overlap, AMBER, CNV) is specific to that tool.

**T2 Testing Strategy, before**

> Run the app on a 10-record synthetic BAM whose expected result is known: a pair overlapping by 40 bases, a pair
> overlapping completely, an abutting pair, a distant pair and a pair with an unmapped mate (random reference, fixed seed).
> Run it once with a plain FASTA and no `output_prefix`, once with the bgzipped FASTA and its `.fai` and `.gzi`, and check
> every CIGAR.

**T2 Testing Strategy, after** (abridged)

> T1 shows that the app behaves sensibly on real BAMs, but for a real read we cannot say in advance exactly what the clipped
> result should be. T2 therefore uses a small made-up BAM in which the correct answer is known by construction: 10 reads
> (5 read pairs) aligned to a random reference sequence, generated with a fixed seed so that it can be re-created (no
> patient data). The pairs cover each situation the app must handle: *[five bullets, one per pair type]*. The app is run
> twice: [...] The CIGAR of every read in the output is then checked against the expected answer. The CIGAR is the code that
> summarises how a read is aligned: for example 80M20S means 80 bases aligned (M) followed by 20 soft-clipped bases (S).

**T1 Test Output, before:** "All expectations were met."
**after:** "All expectations were met in all 17 samples (each BAM holds 68 to 104 million alignment records): *Overlap clipped:*
56.5–62.4% of reads (median 58.4%) and 20.2–23.7% of bases (median 21.2%) per sample [...] *Nothing else clipped:* 0 bases [...]
*Alignment summary unchanged:* all 16 flagstat counts (samtools' summary of how many reads are mapped, properly paired,
duplicates and so on) are the same before and after clipping." plus one sentence explaining the table columns.

**Outcome panel (T2), after:** "On a made-up BAM with a known answer, the app clips exactly the overlapping bases of each
pair, splitting them evenly between the two reads, leaves every other read unchanged, and gives the same result with a plain
and a compressed reference."

**Summary, "Why it is needed", after (abridged):** "In the Atlas CNV (copy-number) workflow, AMBER measures the allele fraction
at common heterozygous SNPs, and PURPLE uses these, with read depth, to estimate tumour purity and copy number. AMBER counts
both reads of an overlapping pair as independent evidence. In data made without UMIs (unique molecular identifiers, molecular
barcodes that allow overlapping pairs to be merged into one consensus read), about 62% of reads overlap their mate. [...]
Clipping the overlap before AMBER removes the effect (see the preliminary analysis)."

**Overall Outcome, after (abridged):** "Technical validation: PASS. Both acceptance criteria are met. On 17 real patient BAMs
the app clips only where the two reads of a pair overlap (56–62% of reads and about a fifth of the bases) and leaves every
read in place (T1). [...] Recommendation: approve v1.0.0 for use before AMBER in the Atlas CNV workflow, accepting the extra
wait before PURPLE (median 20 minutes) and about 28% more per-sample compute (T4). Still to do: add the app to the workflow
and test it end to end."

## Whole-document audit (run before handing back a new page, and after any batch of edits or section rewrite)

For a small fix (a word, a number), the local check in update.md → When the update adds or changes text is enough.

1. **Mechanical checks** (by reading the fetched page): no required section is empty or still holds template placeholder text (except placeholders deliberately left until sign-off or for unfinished work — Navigator, "To be completed"); every test named in a table, heading or cross-reference exists; every acceptance criterion names tests that exist; every acceptance test has all its required parts (dev-doc.md → Testing — required structure); no command holds a placeholder (`<bam>`, `<sample>`, `<job>`) unless it is deliberately left for documented unfinished work; every figure has a numbered caption; every test has its outcome lozenge (except operational tests with no pass threshold); "about N%" figures quoted in more than one place agree. Fix what fails.
2. **Terms at first use.** List this document's niche terms — its own concepts, file formats, sample types, tool names and acronyms (for a read-alignment/CNV page: CIGAR, soft clip, bgzip, `.fai`, `.gzi`, UMI, flagstat, AMBER, COBALT, PURPLE). For each, find its first use and check it is explained there or earlier (rule 1), and explained the same way throughout.
3. **Walk the whole page in order against the section table above**, one row at a time: Page Properties, Summary, Overall
   Outcome, linked documentation, Design (and every figure caption), Changes, PRs, Test setup, General and Acceptance tables,
   test summary table, then each test heading and each part of each test. This is a read-through of every part, not a spot
   check; the mechanical checks cannot judge wording. Report any part you did not check.
4. Read the Summary, Overall Outcome and Changes limitations against the tests: is every claim shown on the page (rule 8)?
5. Check the numbers that appear in more than one place (rule 7) and the test names in headings, tables and cross-references.
6. Check circularity: nothing is judged against the work that motivated the tool (rule 6).
7. Run the reproducibility checklist in `dev-doc.md`.
8. List open reviewer comments (update.md → When the update answers reviewer comments) and report which are answered; do not resolve them yourself.

## Self-check for any paragraph

- Could a clinical bioinformatician who has never seen this tool say, from this paragraph alone, what was done, why, and what
  was found?
- Is every unfamiliar term explained here or earlier?
- Does every outcome name something observable, with numbers where there are numbers?
- Is there a command, ID or hash in the narrative that belongs in the evidence or setup?
