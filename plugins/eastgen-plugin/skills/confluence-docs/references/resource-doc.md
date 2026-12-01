# Controlled File Doc — Creation Guide

Use this reference when the mode is `create resource-doc`. Follow these steps in order.

Clone source: the [Controlled File live template page](https://cuhbioinformatics.atlassian.net/wiki/spaces/DV/pages/4745363735/Controlled+File+doc+template+copy+this+page+s+content+to+create+a+new+resource-doc) (page ID `4745363735`) — see SKILL.md → Live template pages.

---

## Step 1: Gather Inputs

Ask for anything not provided in the arguments:

- **Title**: exact resource name (e.g. `TWE38_POPAF_chr1-22_241126.vcf.gz`, `haemonc_panel_v3_sentieon_250811_260413`)
- **Parent page URL**: Confluence page this should be a child of
- **Jira ticket**: associated ticket URL (`DI-XXXX` or `EBH-XXXX`)
- **Authors**: who was involved in creating and documenting this resource
- **Approved by**: leave blank if not yet known
- **Resource version**: e.g. `v1`
- **DNAnexus file ID**: if uploaded to DNAnexus — omit the row entirely if not applicable
- **Content summary**: what data is in the resource (e.g. "Population allele frequencies for 35 TWE runs, 1444 samples, GRCh38")
- **Non-functional summary**: file format, size, index files, access mechanism (e.g. "VCF.gz with .tbi index", "Apache Iceberg table queryable via AWS Athena")
- **What's new**: differences from previous version, or "First version — not applicable"
- **Reference / publication**: links to papers, GitHub repos, AWS docs, prior Confluence pages
- **Suggested use cases**: which tools, workflows, or pipelines will use this resource
- **Provenance**: how the resource was created — source data, steps taken, commands run, date ranges
- **Testing performed**: what was done to validate the resource
- **Overall Outcome**: pass/fail recommendation, or "To be completed" if not ready

**Done when:** every field above has either a real value or an explicit "leave blank" / "not yet known" / "omit" from the user. Don't go on to Step 2 having silently skipped a field you never asked about.

---

## Step 2: Clone the Live Template and Create the Page

Resolve the parent page ID from its URL (see SKILL.md → Shared conventions), then follow the clone-and-create procedure in SKILL.md → Live template pages, using template page ID `4745363735` and the Content Guide below.

Report the returned page's URL.

---

## Content Guide

**Audience: read [writing-for-approvers.md](writing-for-approvers.md) in full before drafting, and apply it to every part of the page.** Explain niche file formats and concepts at first use, say why each test exists, and keep commands, IDs and hashes out of the Testing Strategy and Expected Outcome prose. Apply the reproducibility checklist in [dev-doc.md](dev-doc.md) to the Provenance section as well. [writing-for-approvers.md](writing-for-approvers.md) → *Resource-docs* says which parts of the guide and its audit apply here; before reporting the page as done, run that audit.

### Page Properties table
Status (leave as DRAFT, yellow lozenge), Jira ticket (link), Authors, Approved by.

### H1: Controlled file summary
A table with these rows — replace each placeholder cell:

| Field | Content |
|---|---|
| Name | Resource name exactly as used in production |
| Version | e.g. `v1` |
| DNAnexus file ID | File ID — omit this row entirely if not on DNAnexus |
| Content summary | What data is in the resource; sample/variant/record counts |
| Non-functional summary | File format, size, indexing, access mechanism |
| What's new? | Differences from previous version, or "First version — not applicable" |
| Reference / publication | Links to papers, GitHub, AWS docs, prior Confluence pages |
| Suggested & tested use cases | What tools/workflows will use this, what was tested |

### H1: Overall Outcome
Short paragraph: is the resource fit for purpose? Example:
> "This variant store has been created from 2,542 normalised MYE VCFs and passes data integrity checks. It is recommended for use as a source for population allele frequency annotation in the haemonc pipeline."

### H1: Provenance
Bullet points and code blocks covering:
- Source data (what went in, date range, counts, origin)
- Steps taken (tools, pipelines, S3 locations, AWS job IDs)
- Any filtering, deduplication, or QC applied to inputs
- Commands run (code block, `bash`)

### H1: Testing
Start with a Testing Summary table (Test | Outcome columns). Then one H2 per test scenario, repeating the same 🦮 emoji as the cloned template (see SKILL.md → Heading emojis):

- **Testing Strategy**: what was tested and why
- **Expected Outcome**: what a passing result looks like
- **Provenance of Results** (the template's expand section), containing:
  - **Link to job(s)** — where the test ran as jobs (DNAnexus, AWS), every job ID as a real hyperlink, not a plain code span (DNAnexus URL patterns: [dev-doc.md](dev-doc.md) → DNAnexus URL patterns)
  - **Commands used** — the actual commands in a `bash` code block, complete enough for the test to be reproduced independently
- **Test Output**: the observed results with values (counts, ranges), then one sentence on how to read any table — not "as expected"
- **Test Outcome**: status lozenge (green = PASS, red = FAIL, yellow = Pass with warning) + narrative
- **Tip panel** (the template's `panel-success`) — one-line plain-English summary

---

## Testing Guidance

Help the user frame their testing appropriately:

- **Data integrity**: record counts, sample counts, file checksums, index validity
- **Content spot checks**: query known variants/samples and verify expected values
- **Provenance verification**: confirm input counts match output counts
- **Format validation**: file can be opened/queried by the intended tool
- **Comparative testing**: compare against previous version or external reference for a subset
- **Boundary/edge cases**: samples with 0 reads, chrM variants, multi-allelic sites

---

## After Creation

Report the page URL. Remind the user:
- Fill in Approved by when ready
- Complete the Overall Outcome section if not done
- To sign off: update the status lozenge to APPROVED, add Approved by + date, lock the page (restrictions "Anyone can view, only some can edit"; add B8_group with edit permission; remove the author from "Specific access" if present; apply) — use `confluence-docs update` for these changes
