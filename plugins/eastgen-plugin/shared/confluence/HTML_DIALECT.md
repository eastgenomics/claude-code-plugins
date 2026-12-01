# Confluence HTML+ dialect (via the bundled `atlassian` MCP server)

Shared reference for every skill in this plugin that reads or writes Confluence pages. Single source of truth — skills point here rather than restating this.

The bundled `atlassian` MCP server is the **v2 endpoint** (`https://mcp.atlassian.com/v2/mcp`). Its Confluence tools (`getConfluenceContent`, `createConfluenceContent`, `updateConfluenceContent`, …) take a body format of `"html"` or `"markdown"` (`content_format` on reads, `body: {format, value}` on writes). **Use `"html"`** — it round-trips cleanly (confirmed live against this vault) and is what the tool descriptions document in full. Reads must also pass **`detail: "full"`** — the default `detail` is a cheap summary with no body. These tools **reject Confluence storage-format XML** (`<ac:structured-macro>`) — never use it, even though it's what the raw Confluence REST API and its templates use internally.

For the canonical format reference, `getContentFormatGuide` (`toolName: "createConfluencePage"` or `"updateConfluencePage"` — the server's internal operation names, not the `…Content` tool names) — call it before authoring unfamiliar markup. How each tool is reached (directly or through the server's discovery layer) is listed once, in `../../skills/confluence-docs/SKILL.md` → Access.

## Basic blocks

Standard HTML: `<h1>`–`<h6>`, `<p>`, `<table>`/`<thead>`/`<tbody>`/`<tr>`/`<th>`/`<td>`, `<a href="URL">`, `<pre><code class="language-python">`, `<ul>`/`<ol>`/`<li>`. Never wrap the body in `<html>`, `<head>`, or `<body>`.

## Confluence-specific nodes (`data-type` attributes, not CSS classes)

| Purpose | Shape |
|---|---|
| Panel | `<div data-type="panel-info\|panel-warning\|panel-note\|panel-success\|panel-error"><p>text</p></div>` |
| Status lozenge | `<span data-type="status" data-color="green\|red\|yellow\|blue\|neutral\|purple">Label</span>` |
| Expand (collapsible) | `<details><summary>Title</summary><p>content</p></details>` |
| Placeholder | `<span data-type="placeholder">prompt text</span>` |
| Task list | `<ul data-type="task-list"><li data-type="task-item"><input type="checkbox"> Item</li></ul>` |
| Decision list | `<ul data-type="decision-list"><li data-type="decision-item" data-state="DECIDED\|UNDECIDED">text</li></ul>` |
| Layout (columns) | `<section data-type="layout-two-equal\|layout-three-equal"><div data-type="column"><p>Column</p></div></section>` |
| Inline card / smart link | `<a href="URL" data-card-appearance="inline">text</a>` |
| Date | `<time datetime="YYYY-MM-DD">label</time>` |
| Mention | `<span data-type="mention" data-user-id="ACCOUNT_ID">@Name</span>` |
| Generic macro/extension | `<div data-type="extension\|bodied-extension\|multi-bodied-extension" data-extension-key="KEY" data-extension-type="TYPE" data-parameters="JSON"></div>` |

For **native Confluence macros**, `data-extension-type="com.atlassian.confluence.macro.core"`. Omit `macroId`/`data-local-id` on new nodes — only copy `data-local-id`, `data-user-id`, `data-id`, `data-collection`, `data-media-id`, `data-resource-id` from content you fetched, never invent them.

**Nesting rules:** task/decision items, headings, and captions are inline-only. List items can't contain headings/tables/panels/expands. Panels can't contain tables/expands/blockquotes/panels. Table cells can contain headings, panels, lists, and a nested expand (`<details data-type="nested-expand">`) but not nested tables or a normal expand.

## Tables

Support `data-number-column`, `data-layout="default|center|wide|full-width"`, `data-width`, row/col spans, `data-colwidth`, and cell `data-background`. Breakout (wide layout) is available on `details`, `pre`, `section`, and sync blocks via `data-breakout="wide|full-width"`.

## Page links — no lazy title-based linking

Unlike storage-format XML, this dialect has no `<ri:page ri:content-title="...">`-style link that resolves by title at render time. Every link is a plain `<a href="...">` to a real URL, which means **you need the target page's real ID before you can link to it.**

**Implication for any multi-page set (a series, a parent + children):** create every page first, collecting each returned page ID, then go back and update pages that need to link to siblings — a two-pass process, not one. Page URLs take the form `{baseUrl}/wiki/spaces/{spaceKey}/pages/{pageId}/{url-encoded-title}` (the title-encoded suffix is optional; Confluence redirects correctly from just `{baseUrl}/wiki/spaces/{spaceKey}/pages/{pageId}`).

Don't rely on native `toc` or `children`-display macros for auto-built navigation of *sibling links* — they display, not link cross-page. Hand-build a short links list in the second pass instead; you already have the real IDs by then, and it's one paragraph.

## Update Mechanics

Every edit to an existing page — including the second pass on pages you created earlier in the same task — starts from its **edit-mode draft**: `getConfluenceContent(content_format="html", detail="full", draft=true)`. That yields the draft body and its `snapshotToken` (`d1:<n>`). The update then sends that token **without** `draft`, which publishes. (`draft: true` on the update only saves the draft — use it only when the user asks for an unpublished change.)

This is what the `updateConfluenceContent` tool description prescribes ("fetch the full draft … and use that content and its returned snapshotToken"). Edits based on the published version (`v:<n>` token) were observed on 2026-11-11 (DV page 4872339479, twice) to show on the page but **not reach the draft**; a user who then opened edit mode and published silently reverted them. Atlassian's REST docs promise a merge into the draft, but CONFCLOUD-80719 reports draft content lost after REST updates — don't rely on it. (A simple 2026-11-13 test did not reproduce the loss — the server merged the edit into the draft — but merging isn't guaranteed.)

Before editing, also fetch the published version (same call without `draft`) and compare the two **titles and bodies**, ignoring serialisation noise that carries no content: `data-local-id`s, the `_parentId` macro parameter, the Page Properties macro's `id` parameter, `data-confluence-metadata` on links, `<strong>`/`<span>` nesting order (bold itself is a real difference) and `&quot;`/`&#39;` entity forms. Everything else is a real difference, **including layout attributes** (`data-breakout`, `data-width`, `data-layout` on code blocks, tables and figures): the editor's "Revert to last published version" would discard a layout-only edit too. Never widen this list to make a comparison pass. A layout-only difference still means stop, but show the user the difference rather than assuming someone typed it — the server has been seen dropping a table's `data-layout` on its own. Any other real difference in title or body means someone has unpublished edits in the editor (the `title` you send would also publish over an unpublished title change) — publishing would publish theirs too — so **stop and ask the user**. If the draft fetch fails, **stop and report the error** — don't fall back to the published token. (Verified 2026-11-13: a page just created through the API returns a draft — `d1:` token — immediately, though its `data-local-id`s differ from the published copy's until the first draft-based publish; take `localId`s from the draft fetch. Full test results: `../../skills/confluence-docs/references/update.md` → Step 4.)

**Repeat this check before every publish attempt** — a retry after a stale token, and a second edit in the same task, included. Someone can edit the draft between your attempts, so each attempt fetches both copies afresh, repeats the title-and-body comparison, and uses the token from that fresh draft fetch (never a token returned by an earlier update). If a granular edit reports the token as stale (`snapshot_stale`) or missing, do exactly that and reapply the edit — don't resend the same payload with a new token. (A published-version token `v:<n>` is *accepted* — the 2026-11-15 test saw `v:4` go through — so the server won't flag that case; never use one.) If it is stale twice in a row, stop and tell the user: someone is actively editing the page. Note the published version (`v:<n>`) you compared against on the first attempt; a retry keeps that baseline rather than taking the version it fetches. After your own publish, the version you re-fetched and verified becomes the new baseline. If a later published fetch (a retry included) returns a higher version than that baseline, someone has published: before reapplying anything, diff the new published body against the one you last verified and tell the user what changed; only then does that inspected version become the baseline. Never overwrite or revert their text; re-base on a fresh draft.

**Concurrent editing on Confluence Cloud** (tested live 2026-11-15 on a private page, with one person typing in the browser editor while the API calls ran — results in `../../skills/confluence-docs/references/update.md` → Step 4). Don't apply Server/Data Center documentation here: Cloud uses a different collaborative engine, and the draft token `d1:<n>` is the editor's step count (`metadata.version.ncsStepVersion`).
- The draft is the live shared document. A person's typing reaches the API draft within seconds (the token moves). An API publish **also publishes everything they have typed so far**, finished or not.
- So a matching draft-vs-published comparison proves only that nobody has typed *yet*. Someone may have the editor open and start typing at any moment. Keep the gap between the comparison and the publish as short as possible.
- Opening the editor, without typing, bumps the token and can rewrite the draft's `data-local-id`s. A token or id fetched before someone opens the editor is stale afterwards, so take ids from the draft fetched just before the publish.
- **Granular `edits` with a stale token fail loudly** (`snapshot_stale`: "Granular edits … from an older draft are not yet supported"). They appear live in an open editor, like a collaborator's typing.
- **A full-body `body` with a stale draft token is accepted, not rejected.** The token is treated as a base revision, and the server three-way merges your body against it. A person's edit in a different paragraph survives. An edit to the **same paragraph** merges by character position, with no warning, and can garble the text on the published page (observed: `P3: REWRITTEN BY PI (confl - HUMAN-Cict test)`).
- The editor's "Saved" / "Update" labels don't show whether anything is unpublished. The draft-vs-published comparison is the only check.

v2 supports two write styles, both based on the draft body and its token, in this order of preference:

- **Granular `edits`** (the default, including for the controlled-doc workflows): `replaceNode` / `insertNodeAfter` / `appendNodeToEnd` etc., targeting a node by its `data-local-id` **from the draft you just fetched**. Use `dryRun: true` first to preview the resulting HTML. Everything outside the targeted nodes is left alone, and a draft that has moved on is reported as `snapshot_stale` rather than merged silently. The server can still re-serialise markup outside the targeted node (nesting order, entity forms, regenerated `data-local-id`s; occasionally a lost trailing space or table `data-layout` — see `../../skills/confluence-docs/references/update.md` → Wrapping an old plain header table → Lessons), so compare the whole dry-run output, and the re-fetched body after the real call, against the original before accepting it.
- **Full-body replace**, only when the change can't be expressed as edits (e.g. a large section rewrite): change only the target span of HTML, keeping everything else byte-for-byte, then `updateConfluenceContent(body={format:"html", value}, snapshotToken)`. A stale token is merged rather than rejected, so fetch the draft and the published version, compare them, then publish the body and token from that same draft fetch — don't fetch the draft again after the comparison, and make no other calls and leave no delay between the comparison and the publish. `dryRun: true` with a `body` only echoes your input: it is not a preview of the merged result.

Either way: fetch the draft and the published version (compare them) → [dry run] → publish → re-fetch **both** the published version and the draft. The published copy must show the change, with the intended title; the draft must carry it too (same differences ignored as above). Read each edited paragraph or cell back from the published copy and check it says exactly what you intended: a merge with someone's typing can corrupt it with no warning. Also compare the rest of the published body with the published version you fetched before the publish, and look for text that is new and outside your edits — a publish takes anyone's unpublished typing live with it. If the draft doesn't match, a touched paragraph doesn't read as intended, or the published body contains such new text, **stop and tell the user** (quote that text). A draft mismatch means publishing from edit mode would revert the change. Don't patch the draft separately (Atlassian advises against external changes to the draft object).

Fetches over about 50 KB are saved to a file by the harness instead of being returned inline. Parse that file rather than fetching again.

**Draft-only updates** (`draft: true` on the update, only when the user asked for an unpublished change) are verified differently: the re-fetched draft carries the change, and the published copy is **unchanged** from before the update. Report that publication is still pending — a draft/published mismatch is the expected result here, not a failure. See `../../skills/confluence-docs/references/update.md` for the full workflow, including sign-off, section-replacement, and table-row patterns.

## Mermaid flowcharts — verified, this org's real mechanism

Confirmed live against `cuhbioinformatics.atlassian.net` (space `DV`), including an actual write: created a test page, added this exact shape via an update, re-fetched, and the extension node survived intact. The vault renders Mermaid via a **Forge macro** ("Mermaid diagram" app). Each diagram is two elements: a code block holding the Mermaid source, immediately followed by the extension `<div>`. The macro reads the **Nth code block on the page, in document order** (0-based `guestParams.index`) — **counting every `<pre><code>` block on the page, not just ones intended for Mermaid.** A code block that has nothing to do with Mermaid still consumes an index slot if it appears earlier in the document. This was confirmed the hard way: a bash example block placed before a Mermaid diagram, with the diagram's `index` set to `0`, rendered the diagram widget pointed at the bash block instead — the fix was setting `index` to `1` (its true position counting all code blocks, not just Mermaid ones).

```html
<details data-breakout="wide"><summary>mermaid</summary><pre><code>flowchart TD
    A[Parse config] --> B{Valid?}
    B -->|yes| C[Run pipeline]
    B -->|no| D[Raise error]
</code></pre></details><div data-type="extension" data-extension-key="23392b90-4271-4239-98ca-a3e96c663cbb/63d4d207-ac2f-4273-865c-0240d37f044a/static/mermaid-diagram" data-extension-type="com.atlassian.ecosystem" data-layout="default" data-parameters="{&quot;layout&quot;:&quot;extension&quot;,&quot;guestParams&quot;:{&quot;index&quot;:0},&quot;forgeEnvironment&quot;:&quot;PRODUCTION&quot;,&quot;embeddedMacroContext&quot;:{&quot;accountId&quot;:&quot;{ACCOUNT_ID}&quot;,&quot;cloudId&quot;:&quot;3419b8d5-6218-492f-bff8-812d5d24cdc7&quot;,&quot;contextIds&quot;:[&quot;ari:cloud:confluence:3419b8d5-6218-492f-bff8-812d5d24cdc7:workspace/b350d1a9-a5de-4ffd-92ef-1992dfdf8f23&quot;],&quot;extensionData&quot;:{&quot;type&quot;:&quot;macro&quot;,&quot;content&quot;:{&quot;id&quot;:&quot;{PAGE_ID}&quot;,&quot;type&quot;:&quot;page&quot;,&quot;version&quot;:1},&quot;space&quot;:{&quot;id&quot;:&quot;{SPACE_ID}&quot;,&quot;key&quot;:&quot;{SPACE_KEY}&quot;}}},&quot;localId&quot;:&quot;{LOCAL_ID}&quot;,&quot;extensionId&quot;:&quot;ari:cloud:ecosystem::extension/23392b90-4271-4239-98ca-a3e96c663cbb/63d4d207-ac2f-4273-865c-0240d37f044a/static/mermaid-diagram&quot;,&quot;extensionTitle&quot;:&quot;Mermaid diagram&quot;}"></div>
```

**Fill in per use:**
- `{ACCOUNT_ID}` — the current user's account ID (`atlassianUserInfo` MCP tool, or read from an existing page you fetched).
- `{PAGE_ID}` — **the page must already exist first** — this is a chicken-and-egg constraint like the page-links one above: create the page (with placeholder content or without its diagrams), then `updateConfluenceContent` to add Mermaid diagrams once you know the page's own ID.
- `{SPACE_ID}` / `{SPACE_KEY}` — from `getConfluenceSpace` (via `executeRead`) (`2903080965` / `DV` for this vault).
- `{LOCAL_ID}` — any unique string per diagram (e.g. a short slug), used only for the inner `localId` in `data-parameters`. Don't add an outer `data-local-id` to the new `<div>` (see the rule on new nodes above).
- `index` — 0-based position counting **every** code block on the page in document order, Mermaid or not (see gotcha above) — not just the Mermaid ones.

Cloud ID (`3419b8d5-6218-492f-bff8-812d5d24cdc7`) and the workspace context ARI are site-wide constants for `cuhbioinformatics` — stable across pages and spaces on this site, safe to hardcode.

**Gotchas:**
- Confluence silently drops macros the site can't resolve — after writing, re-fetch the page (`content_format: "html"`, `detail: "full"`) and confirm the extension `<div>` with `mermaid-diagram` in `data-extension-key` survived.
- Keep Mermaid labels single-line (`<br/>` instead of literal newlines) — `subgraph`, `flowchart`, and edge labels (`-->|"text"|`) all render fine.
- **Check the indexes after writing:** each Mermaid macro's `guestParams.index` must equal the 0-based position, among all code blocks on the page, of the code block immediately before it. When you add a code block before existing Mermaid macros, renumber those macros. A wrong index points the macro at the wrong code block.

**Verified on v2** (test page in a personal space): appending the `<details>` code block and the extension `<div>` as two `appendNodeToEnd` edits worked; on re-fetch the extension node survived with `guestParams.index` intact and the Mermaid source intact. The `index` must count every other code block on the page (the test page had one earlier `<pre><code>`, so the Mermaid block was index 1). The macro's rendering was not checked visually, only that the node persisted. For `{SPACE_ID}`/`{SPACE_KEY}` in a personal space use that space's own ID and `~accountNumber` key.

## Verified live (this vault, `cuhbioinformatics.atlassian.net`)

- `createConfluenceContent` / `updateConfluenceContent` with `format: "html"` translate panels, status lozenges, expand sections, tables, and code blocks to native Confluence macros (originally confirmed on v1 by round-tripping the three template pages; v2 round-trips media, see below).
- v2 `updateConfluenceContent` needs a **`snapshotToken`** (from the latest `getConfluenceContent`/`updateConfluenceContent` response) rather than a version number. For an existing page use the draft's token (`d1:<n>`, from `draft: true`) — see Update Mechanics; a published-version token (`v:<n>`) is accepted but is the case that loses edits. A stale token fails with `snapshot_stale` for **granular `edits`**: re-fetch the draft, repeat the draft-vs-published check, reapply, retry. A full-body `body` with a stale draft token is **not** rejected: the server merges it (see Update Mechanics → Concurrent editing). It does not need the version number to be incremented by hand.
- v2 **does** have partial updates: `edits: [{name, localId, value, arguments}]` with `replaceNode`, `insertNodeAfter`, `insertNodeBefore`, `deleteNode`, `removeNodes`, `moveNode`, `appendNodeToEnd`, `setAttrs`. `localId` is the `data-local-id` of a fetched node (not needed for `appendNodeToEnd`). `body` and `edits` are mutually exclusive. `replaceNode` assigns the new node a fresh `data-local-id`. Verified live: `appendNodeToEnd`, `replaceNode` (several per call, including inside a Page Properties table, with a status lozenge and a `<time>` date), `dryRun`. Also verified (2026-11-15, DV 4872339479, from the pi skill's session): `insertNodeAfter` / `replaceNode` with **many sibling nodes** in one `value` (a whole section of headings, paragraphs, figures and Mermaid blocks); `insertNodeAfter` on a `<tr>` to add table rows; `deleteNode` on `li`/`p`/`pre`; `replaceNode` on a whole table (rebuilt from the fetched HTML, ids stripped); three Mermaid macros on one page (indexes 0, 1, 2 when they are the first code blocks); three PNG figures embedded as `media-single` (a requested 100% width came back as 680 px).
- **`replaceNode` must target exactly the node type you replace.** `localId` on a `<td>` with a `<p>` value **removes the cell and hoists the paragraph out of the table** (observed live; corrupted a Page Properties table). To change a cell's text, target the **`<p>` inside it** and send a `<p>`; to replace a whole cell, target the `<td>` and send `<td><p>…</p></td>`. In a fetched body, the `td`'s `data-local-id` comes first and the `p`'s second — don't mix them up. Always `dryRun: true` a multi-edit batch and read the echoed HTML first.
- Re-verified in Claude Code (2026-10-31, private throwaway page in a personal space): a published-version fetch's `snapshotToken` is *accepted* by `updateConfluenceContent`. **Superseded 2026-11-11:** accepted is not safe — such edits can miss the edit-mode draft and be reverted by the next UI publish, so always base edits on the draft (Update Mechanics). A `dryRun` batch of two `replaceNode` (on the `<p>` inside table cells) + one `appendNodeToEnd` returned `dry_run_validated` with the table intact, and the page version stayed at 1.
- `setAttrs` passed dry-run validation but had **no visible effect** when tried on `data-background` — don't rely on it; use `replaceNode` instead.
- `<code class="language-bash">` came back as `language-shell`; Mermaid source in a `<pre><code>` round-trips (`-->` is escaped as `--&gt;` in the HTML, which is fine).
- Confluence silently drops macros the site can't resolve — after writing, re-fetch the page (`content_format: "html"`, `detail: "full"`) and confirm anything unusual (e.g. a Forge macro extension node) survived.

## Images and Attachments

Verified live on v2 (image attached to and embedded in a page). Local files **cannot** be referenced by path in a body, and the MCP server never receives file bytes — upload is a **prepare (MCP) → upload (local curl) → embed (MCP)** sequence:

1. **Prepare**: `createConfluenceAttachment` (via `executeWrite`) with `cloudId` and `inputs={contentId, localFilePath, fileSize}`. `fileSize` is optional but **must be ≥ 1 if passed** (get it with `stat -c %s`); don't pass `0`. The page must already exist. Returns `data.uploadCommand`, a ready-made `curl … --form 'file=@"<path>"'` with a short-lived bearer token (max 100 MB).
2. **Upload**: run `uploadCommand` with Bash, adding `-sS -o <file>` (a file in `$TMPDIR`), then print only `title`, `id` and `fileId` from the saved JSON, so the response and progress noise don't echo the bearer token again. If `id` or `fileId` is missing, the upload failed (e.g. an expired token returns an error JSON): report it and don't embed. One prepare call per file — each returns its own token. The JSON response contains `id` (`att…`), `title`, `mediaType`, and **`fileId`** (a UUID). The `fileId` is the media ID. Don't echo the bearer token back to the user or paste it in files.
3. **Embed**: the collection is `contentId-<pageId>`. Add the HTML below with `updateConfluenceContent` — easiest as `edits: [{"name":"appendNodeToEnd","arguments":{},"value":"<html>"}]` with the current draft `snapshotToken` (see Update Mechanics) (or `insertNodeAfter` a known `localId` for positional placement), or include it in a full `body`.

| Display | HTML |
|---|---|
| Image (block) | `<figure data-type="media-single" data-layout="center" data-width="80" data-width-type="percentage"><div data-type="media" data-media-type="file" data-id="FILE_ID" data-collection="contentId-PAGE_ID" data-alt="name.png"></div></figure>` |
| File card(s) | `<div data-type="media-group"><div data-type="media" data-media-type="file" data-id="FILE_ID" data-collection="contentId-PAGE_ID" data-alt="file.pdf"></div></div>` |
| Inline file/image | `<p>See <span data-type="media-inline" data-media-type="file" data-media-id="FILE_ID" data-media-collection="contentId-PAGE_ID" data-alt="file.pdf"></span>.</p>` |

Notes:
- Add `<figcaption>…</figcaption>` inside the `<figure>` for a caption. Prefer percentage widths (80 diagrams/charts, 60 screenshots).
- Confluence may rewrite a requested percentage width to a pixel width (observed: `80%` → `544px` for a 3780×1736 PNG). Re-fetch to check, and re-edit with `replaceNode` if it renders too small.
- External images need no upload: `<img src="https://…" alt="…" width="400">` (public URL only).
- `listConfluenceAttachments` (`contentId`) shows what is already attached; use its `fileId`/`id` rather than guessing. Never invent `data-id` / `data-collection` values.
- Download: `downloadConfluenceAttachment` (`attachmentId`, `outputPath`) returns a local curl command, same pattern.
- Registered documents in this vault are controlled — only attach files to a controlled page when the user asks for it.
