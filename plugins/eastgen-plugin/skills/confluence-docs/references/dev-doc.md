# Development & Testing Doc — Creation Guide

Use this reference when the mode is `create dev-doc`. Follow these steps in order, **starting with Step 0**.

Clone source: the [Development & Testing live template page](https://cuhbioinformatics.atlassian.net/wiki/spaces/DV/pages/4745560161/Development+Testing+doc+template+copy+this+page+s+content+to+create+a+new+dev-doc) (page ID `4745560161`) — see SKILL.md → Live template pages.

---

## Step 0: Read the writing guide (required, before anything else)

Read [writing-for-approvers.md](writing-for-approvers.md) in full. **Every part of the page is written to it** — Page Properties, Summary,
Overall Outcome, linked documentation, Design, Changes, PRs, Test setup, both testing tables, the test summary table, every
test heading and every part of every test, and every figure caption — not just the sections it names most often. Also read
[design-diagrams.md](design-diagrams.md) before the Design section.

**Done when:** you can state in one sentence who the reader is (a senior clinical bioinformatician who does not know the tool or
the domain) and you have read the section table that says how each part of the page is written. Do not draft any text first.

---

## Step 1: Gather Inputs

Ask for anything not provided in the arguments:

- **Title**: name and version of the tool (e.g. `augean v2.0.0`, `eggd_vep v1.3.0`)
- **Parent page URL**: Confluence page this should be a child of
- **Jira ticket**: associated `DI-XXXX` URL
- **GitHub repo or PR links**: used to fetch README, docs/, and PR content
- **Driver / Navigator / Approver**: leave blank if not yet known
- **Changes**: what changed from the previous version (or "First release", then the inputs, outputs, runtime and limitations — see the Content Guide)
- **Overall Outcome**: pass/fail recommendation, or "To be completed" if not ready

**Done when:** every field above has either a real value or an explicit "leave blank" / "not yet known" from the user. Don't go on to Step 2 having silently skipped a field you never asked about.

---

## Step 2: Fetch GitHub Content

If a GitHub repo or PR link is provided, fetch:

- `README.md` — for the tool summary and purpose
- Every file actually present under `docs/` (`architecture.md`, `testing.md`, `config-guide.md`, etc.) — for design and test details
- The PR page — for commit hash, file counts, and PR description

Use this content for **facts only**. It is written for developers, so rewrite it for the approver as the writing guide requires
(explain niche terms, give the reason, report values); never paste README or `docs/` text into the page. Do not ask the user to
re-describe work that is already in GitHub.

**Done when:** `README.md` and every `docs/*.md` file that exists in the repo has been read at least once — not just the first one found — or there is no repo/PR link to fetch from.

---

## Step 3: Clone the Live Template and Create the Page

Resolve the parent page ID from its URL (see SKILL.md → Shared conventions), then follow the clone-and-create procedure in SKILL.md → Live template pages, using template page ID `4745560161` and the **Content Guide** below.
Write **every** section's text to the writing guide *before* the create call, in the writing order given in the Content Guide.
Do not create the page with rough or developer-voiced text meant to be tidied later: the page is the controlled record from its
first version. Where something is not yet known (an unfinished test, Navigator), leave the template placeholder verbatim.

**Design diagrams go in straight after the create call**, in the same task: Mermaid macros need the page's own ID and PNG
figures need an attachment on an existing page, so neither can be in the create body. Put the Design text (with its intro
sentences and figure references) in the create call, then add the diagrams with the update flow on a fresh draft
([design-diagrams.md](design-diagrams.md) → Putting them on the page). Draft figures that show real values once the tests
they come from are done. Then run Step 4 — after the diagrams are in — and report the page's URL.

---

## Content Guide

**Audience: [writing-for-approvers.md](writing-for-approvers.md) (Step 0) applies to every section below, with no exceptions.** The approver is a
technically capable senior clinical bioinformatician who does not know the tool or the domain. In every section: explain
niche concepts at first use, say why, report observable results with values, keep commands, IDs and commit hashes out of the
narrative (they go in Test setup, Provenance of Results and Evidence), and make sure every claim is shown by a test on the
page. The section-by-section table in that file says how to write each part; the notes here add the dev-doc specifics.

**Writing order:** Design, then Test setup and the tests, then Changes and the two tables, then **Summary and Overall
Outcome last**, then the audit (Step 4).

### Page Properties table
Fill: Status (leave as DRAFT, Yellow lozenge), Jira ticket (link), Driver, Navigator, Approved by. Leave Navigator as the
template placeholder until sign-off (the dev-doc header has no approval-date row).

### H1: Summary
Four short parts: **What it is**, **Why it is needed**, **What this report covers** (the tests, what it does not cover, what
is not yet done, technical rather than clinical), **Points to note** (real caveats with numbers and test references). Define
the tools and sample types the reader needs. Link background documents and label them as background.

### H2: Overall Outcome
A `panel-success` (or `panel-error`) with **Technical validation: PASS/FAIL** as a status lozenge, one paragraph that gives each
acceptance result with its key value and test reference, a **Recommendation** (approve for what use, accepting which costs)
and **Still to do**. Flag the recommendation to the author as their judgement. Leave "To be completed" only if the tests are
not finished.

### H1: Useful linked documentation
Table of `Summary | Link | Comment` rows: GitHub repo, architecture/testing docs, Jira ticket, the input or
reference files the tool depends on, the validation scripts and results. Each Comment says in plain words what the reader will
find. Label background material (earlier analyses) as background.

### H1: Design
Pipeline/architecture overview and key design decisions, written for the approver. Use H2 subsections: why it matters, what the
tool does, effect downstream (plus Config, Database, Data quality handling where relevant). **Include diagrams** for any
process or concept that is not obvious: Mermaid flowcharts for processes and workflows, PNG figures for anything drawn to
scale ([design-diagrams.md](design-diagrams.md)). Define every concept the tests rely on here, before any figure or test uses it.

### H1: Changes
Bullet list of changes from the previous version, or "First release." with the inputs, outputs, runtime and limitations.
Gloss technical items briefly. **Limitations must match the tests**: say what was checked and what was not.

### H1: PRs
Linked PR(s): `PR #N — <title>` linked to the PR URL, one line on what it contains, and follow-up issues with a few words each.

### H1: Test setup (may be titled "Technical validation setup")
Identification: project, release branch and merge commit, app ID and version, app asset, input image or reference with its
version, developers and authorised users. **The tested commit and the app or applet ID that was tested**, so that the app
published after sign-off can be checked against them (proposed in the draft Development Manual; good practice regardless). **Reproducibility rows** (see the checklist below): where the scripts and evidence are
saved and what "analysis repo `<hash>`" means, tool versions, projects that must be kept.

### General testing and Acceptance testing tables
General testing: one row per level (Unit, Static analysis, Regression, Integration, Operational) with *What it shows* in plain
words, *How and where* (links; where the evidence is saved; no reference to a test that does not exist) and the outcome.
Acceptance testing: criteria as observable statements, the tests that show them, the outcome. Operational tests (run time,
cost) are not acceptance tests: they appear in the General table and carry no "(acceptance criterion N)" label.

### H1: Testing — required structure

**Reviewers will not sign off without all of the following in every test case.** A flat bullet list of outcomes is insufficient.

Structure:

**H2: Summary table** — one row per test: its name (same wording as the heading, including its `Tn`, and the Acceptance table), what it shows in plain
words, and a Green PASS / Red FAIL **status lozenge** (not ✅ emoji). An operational test with no pass threshold gets no
lozenge: its row says "Operational (no pass threshold)".

**H2 per test: `Tn — <Test name>`** — each test case is its own H2, repeating the same 🐕‍🦺 emoji as the cloned template (see SKILL.md → Heading emojis). Every H2 must contain:

1. **Testing strategy** — why the test exists (the question it answers), what is known or fixed, what is varied (bullets
   for several cases), and how the result is checked, with every niche term explained. Written for the approver, not the
   developer: no commands, IDs or commit hashes here (they go in Provenance of Results). See
   [writing-for-approvers.md](writing-for-approvers.md).
2. **Expected outcome** — what a passing result looks like, as observable results with the values. Never judge a result
   against the preliminary analysis that motivated the work.
3. **Provenance of Results** `[expand]` — collapsible section containing:
   - **Link to job(s)** — every DNAnexus job ID as a **hyperlink** (see URL format below). Plain `code` spans are not sufficient.
   - **Commands used** — the actual `dx run` / `dx describe` / `dx cat` commands in a `bash` code block, including the exact app/applet ID, all `-i` inputs, and `--destination`.
   - The code blocks must be comprehensive enough to allow each test to be independently reproducible. See the
     **Reproducibility checklist** below.
4. **Test output** — the observed results with values, as a short list (range and median for measurements; counts for
   pass/fail checks), then one sentence saying how to read the results table. Not "All expectations were met."
5. **Evidence** (H3) — one sentence saying what the evidence files are and how to read them, then one bullet per thing shown,
   each stating the conclusion and the value, followed by the commands and their output in code blocks.
6. **Test outcome** — a Green/Red **status lozenge** (PASS / FAIL). Not a text word, not an emoji.
7. **Tip panel** — one-line plain-English conclusion that also states its scope (for example "each individual read is shown to
   be correct in T2"). This is the `panel-success` div the template already contains.

An **operational test** (run time, cost) may omit Strategy/Expected Outcome/lozenge, but it must still explain every term its
tables use (workflow arms, tools, what "delay" is measured against) and say how run time and cost are computed.

#### Reproducibility checklist (do this before reporting the page as done)

Another bioinformatician must be able to re-run every test years later. For each test check:

- **No placeholders in Commands used** (`<bam>`, `<sample>`, `<job>`), except in a test deliberately left unfinished and
  documented as such. Where a command runs once per sample or file, show a
  loop over the literal inputs (`while read sample file; do ... done <<'EOF' ... EOF`) and say **where each input came from**
  (the list, the query or the earlier test that produced it). Confirm the loop matches the real jobs (`dx describe` the jobs
  and compare inputs, folder, name).
- **Inputs and results are identified**: input file IDs in a table column, output folder, job IDs as links, result tables
  as file IDs. Write every file ID **project-qualified** (`project-xxxx:file-xxxx`): a bare `file-xxxx` can resolve to a
  different project (see the `dnanexus` skill on project-qualified IDs).
- **Evidence scripts and their output live on DNAnexus**, in the testing project (for example
  `/validation_scripts/<commit>/`), not only in a private or personal repository. The page must say what "analysis repo
  `<hash>`" means and where the files are. Upload with `dx upload` (confirm with the user before writing to a DNAnexus project), then verify each file by md5 against the original.
- **Helper scripts run elsewhere**: no hard-coded local paths; work and results directories and inputs set by environment
  variables or arguments; state kept outside the script is reconstructable from files on the page or the project. Test by
  running in a clean directory and comparing the regenerated tables with the originals (byte-identical, or explain the
  difference).
- **Tool versions are recorded** (dx-toolkit/dxpy, Python, jq, samtools and any other tool the evidence commands use).
- **Projects that must be kept** are listed (jobs, inputs, references, preliminary-analysis results the test reads), and
  anything the sign-off record depends on is in a `004_` project, not a `003_` one that is auto-archived or deleted
  (`dnanexus` skill → development-lifecycle.md → DNAnexus project naming; team practice, not yet stated in the approved manual).
- **Anything read from an expiring source** (CI logs, temporary storage) is saved as a file in the project, or noted as
  expiring.
- **One current evidence folder, and a map from tests to scripts** (recommended practice). Keep a single current folder of scripts, result tables,
  evidence and inputs (named by the analysis-repo commit, for example `/validation_scripts/<commit>/`), and archive older
  versions in `/validation_scripts/_superseded/` with a note saying what each was. Put a `TESTS_AND_SCRIPTS.md` in the folder
  with one row per test (and per General-testing level): what was run, the script or command, the evidence script and output,
  the result table, and a section for names kept from an earlier numbering of the tests. Remove code and tables for steps the
  report no longer uses (they stay in git history and the archive). Regenerate the tables with the tidied scripts and compare
  them with the originals before archiving anything.
- **"Commands used" shows what was run, literally.** Where a command ran in the shell, show it with real IDs. Where an
  evidence script read the results, show the call to that script (`bash t3_evidence.sh`), not a made-up per-job command with
  `<job>` placeholders. Where a script called an API (for example `job_describe`), say so and show one real job as an
  example that was read again for the report.
- Put the answers in **Test setup** as rows (scripts and evidence location, tools, projects to keep).

#### Consistency checks after any edit to the Testing section

- Every acceptance criterion row lists tests that still exist; every test heading that says "(acceptance criterion N)" has
  a matching row. Operational tests (run time, cost) are labelled as such and are not acceptance tests.
- Test names in the General testing table, the Acceptance table, the Summary table and the headings agree.
- Mermaid indexes still match their code blocks after any code block was added or removed (HTML_DIALECT.md → Mermaid
  flowcharts → Gotchas), and, after a batch of edits or a section rewrite, the whole-document audit passes (Step 4).

#### DNAnexus URL patterns

Strip the `project-` / `job-` prefix from IDs when building URLs:

```
# Job monitor page
https://platform.dnanexus.com/panx/projects/{PROJECT_ID}/monitor/job/{JOB_ID}
# e.g. project-J8F1vK845FGG0pVG2vfQ4J34  →  J8F1vK845FGG0pVG2vfQ4J34
#      job-J8F9Pgj45FG99zqBFJ6gZ1Kv      →  J8F9Pgj45FG99zqBFJ6gZ1Kv

# Data folder
https://platform.dnanexus.com/panx/projects/{PROJECT_ID}/data/{FOLDER_PATH}
```

#### Reusing the cloned Test Scenario blocks

The cloned template already includes five ready-to-fill `Test Scenario Title` H2 blocks, each with the `Provenance of Results` expand, a status lozenge for Test Outcome, and a tip panel for the summary — reuse that exact shape for every test case rather than building it by hand. If the release has fewer than five tests, delete the extra blocks; if it has more, duplicate one of the existing blocks rather than inventing a new macro shape. The template blocks don't contain the **Evidence** part: add it to each block as an H3 `Evidence` (after Test output, before the outcome lozenge) holding a sentence, bullets and code blocks — plain HTML, no macro.

---

## Step 4: Whole-document audit

Before reporting a new page as done, and again after any batch of edits or section rewrite, fetch the page and run the whole-document audit
in [writing-for-approvers.md](writing-for-approvers.md) → *Whole-document audit*: the mechanical checks (empty or placeholder
sections, references to tests that don't exist, criteria naming missing tests, acceptance tests missing a required part,
placeholders in commands (except those deliberately left for documented unfinished work), figures without captions, missing outcome lozenges (operational tests with no pass threshold excepted), inconsistent "about N%" figures), the
terms-at-first-use check, and **a walk through the whole page in order against the writing guide's section table, checking
every part**. Then check by reading that every claim in the Summary, Overall Outcome and Changes limitations is shown by a
test, that no result is judged against the work that motivated the tool, and that numbers quoted in more than one place
agree. Report what you found and fixed, and what is left for the author. (A small fix to an existing page needs only the
local check in update.md → When the update adds or changes text.)

**Done when:** every mechanical check passes or is reported, every niche term has been checked at its first use, and the
whole-page walk-through covered every part (or you have listed the parts you didn't check).

---

## Before the navigator review

The Development Manual's Review section has the **navigator review the page before the story moves to SIGNOFF** (unless
the update is relatively simple), with comments raised on the page. Make the page ready for that review by checking each of
the reviewer's questions below (taken from the manual's Review section as of 2026-11; check them against the current approved
manual if in doubt):

- Are design considerations recorded, in the page or in the Jira ticket?
- Does the page explain why the work is being done?
- Is the dev-doc template used correctly?
- Is the testing sufficient to show the changes are correct?
- If there are unit tests, have they passed and is that recorded?
- **Has downstream compatibility been considered?** The audit does not check this. Say in Design (effect downstream) or
  Changes which later steps, apps or workflows use the output, and whether they are affected.

Tell the user which of these you could not answer from the page.

## After Creation

Report the page URL and the audit result (what you found and fixed, what is left for the author). Remind the user:
- Fill in Driver / Navigator / Approved by when ready, and ask the Navigator to review the page before the story moves to SIGNOFF
- Complete the Overall Outcome section
- To sign off (Approver only; steps from the manual's Review section): update Status lozenge to APPROVED, add the Approved by name and date, lock the page (restrictions "Anyone can view, only some can edit"; add B8_group with edit permission; remove the author from "Specific access" if present; apply), then move the Jira ticket to DEPLOY TO PROD (or WAIT TO DEPLOY). Use `confluence-docs update` for the page edits; the restrictions are set in the Confluence UI.
