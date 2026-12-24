---
name: publish-page
description: Publish something built in Claude Code and return a link. Interactive content (a chart people can hover over or zoom, a calculator, a small tool) goes as one self-contained HTML page, or a PDF, to the team's DNAnexus pages project (egg_artifacts) with a 3-month link. Everything else (write-ups, plans, reports, explainers, diagrams) goes to the Shared Resources (SR) Confluence space, organised under parent/child pages, with a public access link if it has to be shared beyond the bioinformatics team.
allowed-tools: Bash, Read, Write
---

# Publish a page

Two destinations, chosen in §1:

- **Interactive content** → a file on DNAnexus, with a 3-month link (§3–§8).
- **Static content** → a page in the **Shared Resources (SR)** Confluence space (§9).

Rolled out to the team on 2026-12-12 (DI-4529). Background on the DNAnexus pages project is at the end.

## DNAnexus: how it works

The page is uploaded as a file to the team's pages project on DNAnexus by
`scripts/publish_page.py` (dxpy). The script then makes a pre-authenticated download link valid
for 3 months, with `?inline` appended so the browser shows the page instead of downloading it.
It takes about 4–5 seconds.

HTML is the default output. A PDF can be published the same way; it opens in the browser's PDF
viewer.

Tell the user what that means before they publish to DNAnexus:
- **Anyone with the link can open the page**, from any network, without a DNAnexus login, until
  the link expires. The link is the only protection.
- After 3 months the link stops working. The file stays in the project until someone deletes it.
  A new link can be made for it.
- A published file can't be edited. A fix means a new file and a new link.
- To take a page down before the link expires, delete the file. Its link stops working within
  about a minute.

## DNAnexus configuration

| Setting | Value |
|---|---|
| Pages project | `project-JGK2v1j4ZzZkfVZFPqzbbzZj` (`003_261211_egg_artifacts`, aws:eu-central-1). The commands below use this ID directly, because shell variables don't carry over between Bash calls. |
| Folder | `/pages/YYYY-MM/` (current month; the script sets it) |
| File name | `<name>-<6 hex>.html` (or `.pdf`); the script makes it, see §6 |
| Link lifetime | 3 months (90 days), the default and the longest allowed. Use `--days N` only if the user asks for a shorter link |
| File types | `.html` (default) or `.pdf` |
| Size limit | 20 MiB |

## 1. Is a page the right output?

The team's rule: static content goes to Confluence, and DNAnexus is only for content that
needs interactive elements.

- A write-up, plan, report, meeting notes, or an explainer whose diagrams and charts don't need
  to be interactive → **Confluence (§9)**. Confluence pages can hold Mermaid diagrams and
  images.
- Something interactive (a Plotly chart people hover over or zoom, a calculator, a small tool)
  → DNAnexus (§3 onwards).
- If it has to be interactive, it goes to DNAnexus, even if people will also want to discuss it.
  Otherwise it goes to Confluence.
- A PDF → DNAnexus only if the user asks for a PDF link rather than a Confluence page.
- Controlled documentation (development/testing evidence, controlled files, manuals/policies,
  release sign-off) belongs in the Documentation Vault (`DV`), not here: use the `confluence-docs`
  skill.

## 2. Content rules (apply to both destinations; check before building, and again before publishing)

- No patient-identifiable data: no names, NHS numbers, dates of birth, hospital numbers or
  sample IDs.
- No per-sample variant-level data (positions, HGVS, VAF, classifications), even aggregated.
  If the user needs that, say so and stop.
- No credentials, tokens, or internal hostnames that aren't already public.

## 3. Build (DNAnexus)

- Make an HTML page unless the user asks for a PDF.
- One self-contained `.html` file in the session's scratch directory. Libraries may load from
  public CDNs (for example Plotly from `cdn.plot.ly`; this works through the `?inline` link).
  No other local files: images and data go inside the HTML.
- Give the file a short, descriptive name, such as `run-qc-summary.html`. The script turns it
  into the published name (§6).
- At most 20 MiB.
- Read the finished file in full before publishing.

## 4. Check the DNAnexus login

```bash
dx whoami
```

It must print the team's **agent account**, not a person's own login (see the `dnanexus` skill,
Authentication). If you don't know the agent account's username, ask the user rather than
guessing from the name. If it prints anything else, or isn't logged in, stop and tell the user. On a baseline laptop
(`/etc/baseline/host.yml` exists; the team's `claude` wrapper supplies the agent token from the keyring) the fix is theirs: store or unlock the agent token and restart `claude`
(see the `dnanexus` skill, Authentication); elsewhere ask them to run `! dx login --token "$DNANEXUS_API_TOKEN" --noprojects`.
Don't log in yourself, and never print or echo the token. The script checks the account's access to the pages project itself (§6).

## 5. Ask before publishing (DNAnexus)

Show the user:
- the file name, title and a one-line summary;
- the file size;
- that anyone with the link can open it for 3 months, from anywhere;
- that it can't be edited, and only taken down by deleting the file.

Publish only after they say yes.

## 6. Publish (DNAnexus)

Run the script in one Bash call with a 300000 ms timeout (the script waits up to 120 s for the
upload to close), with the Python that `dx` uses (so dxpy and the DNAnexus login are the same as
for `dx`):

```bash
"$(sed -n '1s/^#!//p' "$(command -v dx)")" "<this skill's directory>/scripts/publish_page.py" "<the .html or .pdf file>"
```

That reads the interpreter from the first line of `dx`. If `dx`'s first line is
`#!/usr/bin/env python3` (or has arguments), the command fails with "No such file or directory".
Then use the `python3` that `dx` runs under instead: check that
`python3 -c "import dxpy"` works with it first, and never `pip install` anything.

It:
1. **Checks the file:** `.html` or `.pdf`, not empty, at most 20 MiB.
2. **Checks the login:** the account has `UPLOAD` or `CONTRIBUTE` on the pages project (never
   `ADMINISTER`), and the project doesn't restrict downloads.
3. **Names the file** `<name>-<hash>.<ext>`:
   - `<name>` is the file's own name in lower case, with any run of other characters turned
     into `-`, cut to 60 characters;
   - `<hash>` is the first 6 hex characters of the SHA-256 of the content. Different content
     rarely shares a name. The same file published again gets the same name, and the script
     reuses the file already there instead of uploading a copy, but only if the full SHA-256
     stored on that file (its `sha256` property) matches. Any other file with that name
     stops the script with an error: rename the local file and publish again.
4. **Uploads** the bytes it checked and hashed to `/pages/YYYY-MM/`, with the full SHA-256 as
   the file's `sha256` property, waits for the file to close, and makes the link.

It prints one line of JSON:

```json
{"url": "https://dl.ec1.dnanex.us/F/D/…/run-qc-summary-3f9a1c.html?inline", "name": "run-qc-summary-3f9a1c.html",
 "file": "project-…:file-…", "folder": "/pages/2026-12", "reused_existing_file": false,
 "expires": "2027-03-11 16:40 UTC", "published_by": "user-…", "seconds": 4.4}
```

Check that `published_by` is the agent account. On failure it prints one `ERROR:` line and exits
1. Report that line as it is, and don't retry with other settings or another account.
`--dry-run` checks the file and prints the published name without uploading.

The script needs these hosts, so in auto mode list them in `allowed_domains`:
- `api.dnanexus.com`;
- `dl.ec1.dnanex.us`;
- `dnanexus-eu-central-1-platform-upload-prod.s3.eu-central-1.amazonaws.com` (upload).

If it fails with `DNAnexus request failed: PermissionDenied` or `InvalidAuthentication`, stop. Tell
the user the agent account's login, or its access to the pages project, needs fixing.

## 7. Report (DNAnexus)

Give the link (`url`) first. Then:
- the published name and `file` (`project-…:file-…`, for taking it down);
- the expected expiry date (`expires`, worked out locally: the org's link cap could shorten it);
- that anyone with the link can open it.

## 8. Take-down (DNAnexus)

When the user asks to take a page down before its link expires, confirm the file with them first:

```bash
dx describe "project-JGK2v1j4ZzZkfVZFPqzbbzZj:file-xxxx"
```

Then remove it, which needs `CONTRIBUTE` on the project:

```bash
dx rm "project-JGK2v1j4ZzZkfVZFPqzbbzZj:file-xxxx"
```

The link stops working within about a minute. Once it does, it returns `404 NoSuchKey` (tested).
Copies people have downloaded can't be recalled.

## 9. Publish to Confluence (SR space)

Use the bundled `atlassian` MCP server (the v2 endpoint). Find its tools with `ToolSearch: query
"+atlassian"`. Call the primary tools (`createConfluenceContent`, `updateConfluenceContent`,
`getConfluenceContent`, `searchConfluence`) directly, and the rest through `discover` and
`executeRead` / `executeWrite` / `executeDestructive` (`name`, `cloudId`, `inputs`). In Claude Code
every tool is prefixed `mcp__plugin_eastgen-plugin_atlassian__`. Always pass
`cloudId: "cuhbioinformatics.atlassian.net"`. If a call reports the server needs authentication,
direct the user to `/mcp`. The `confluence-docs` skill's Access section lists the tools and their
parameter casing, and `../../shared/confluence/HTML_DIALECT.md` is the reference for the HTML body
format, Mermaid, images and attachments and update mechanics (snapshot tokens); read it when the
page needs more than plain text, tables and links.

The operations named in this section were checked on this site on 2026-12-21. If `discover` doesn't
return one of them, or its inputs differ from what is written here, stop and tell the user. Never
find another route to publish a page or make it public.

### Default location

| Setting | Value |
|---|---|
| Space | **Shared Resources**, key `SR`, space ID `4163993604` (https://cuhbioinformatics.atlassian.net/wiki/spaces/SR/overview) |
| Space home page | `4163993879` (the root for new top-level folders and pages) |
| Content type | `page` |
| Title | `YYMMDD <Title>` (today's date, then a short descriptive title), as the existing SR pages do |

Use SR unless the user names another space. Don't use `DV`, even if the user names it: tell them
controlled documentation goes through the `confluence-docs` skill (§1). The SR IDs above are
defaults only. If the user names another space, look up its ID and home page with
`executeRead` → `getConfluenceSpace` (`inputs={"spaceIdOrKey":"<key>"}`), and use them, in place of
the SR values, for every step below: the parent lookup, space instructions, create calls and the
report URL. `<space id>` and `<home page id>` below mean those values (the SR defaults, unless
another space was named).

### Keep the space organised

SR is organised as **folders by topic** directly under the space home page (in another space,
follow whatever structure it already has), with the dated pages
for that topic inside (for example the folders `Genie` and `Community Cloud`). Before creating
anything:

1. List what is there:
   `executeRead` → `getConfluenceContentDescendants` with `inputs={"contentId":"<home page id>"}`.
   Search (`searchConfluence`, CQL such as `space = <key> AND title ~ "..."`) if the topic
   may be nested deeper.
2. **Pick the parent:**
   - A folder or page for this topic already exists → create the new page under it.
   - The page is a sub-part of an existing page (a section of a larger piece of work, a
     follow-up to a specific page) → create it as a **child of that page**.
   - No suitable parent exists → create a **folder** for the topic under the space home
     (`createConfluenceContent`, `contentType: "folder"`,
     `parent: {"spaceId": "<space id>", "parentContentId": "<home page id>"}`), then the page inside it.
   - Several pages on one subject, with one that introduces the rest → create a parent page for
     the overview and make the others its children.
3. Use an existing topic's name rather than a near-duplicate ("Genie", not "Genie website").
   Titles must be unique across the whole space, not just within the parent, so check for a
   clash before creating, with an exact match (`searchConfluence`, CQL
   `space = <key> AND title = "<exact title>"`), not the fuzzy `~` search above.
4. Never move, rename, or delete existing content in the target space to tidy it. If it looks like it needs
   reorganising, suggest that to the user.

### Ask before publishing

Show the user: the title, the parent it will go under (and whether a new folder or parent page
will be created), a one-line summary, and whether it will have a public link (below). Create the
page only after they say yes. The space is visible to everyone with access to it, and a page
can't be recalled once seen.

### Create

1. `getConfluenceSpace` (`inputs={"spaceIdOrKey":"<key>"}`, `SR` by default) once per task, and
   apply any space instructions to the whole body.
2. `getContentFormatGuide` (`inputs={"toolName":"createConfluencePage"}`) and use the HTML format
   it describes, never Confluence storage XML.
3. **Prepare the figures first, before creating anything.** For a page with figures:
   - Make each figure a PNG. Confluence can't take inline SVG. Headless Chromium works
     (find one first, in the same Bash call as the screenshot because variables don't carry over:
     `browser=$(command -v chromium chromium-browser google-chrome | head -n 1)`. If it is empty,
     say so and stop, rather than creating a page without its figures). Keep the files under
     `$TMPDIR`:
     `"$browser" --headless --no-sandbox --disable-gpu --hide-scrollbars --force-device-scale-factor=2
     --window-size=<viewBox w>,<viewBox h> --screenshot="$TMPDIR/fig.png" "file://$TMPDIR/fig.html"`,
     with the SVG given explicit `width` and `height` in a minimal HTML page.
     `--no-sandbox` is there because Chromium's own sandbox usually can't start inside the Bash
     sandbox.
   - **View each PNG with Read.** Check it rendered (not blank or clipped) and apply the §2
     content rules to it as well as to the text: plots and screenshots are where patient or
     variant-level data tends to show up.
   If any figure can't be rendered or fails the check, don't create the page; tell the user.
4. Create any new folder or parent page, collecting each returned ID.
5. `createConfluenceContent` with `contentType: "page"`, the title, `body: {"format":
   "html", "value": "…"}` and `parent: {"spaceId": "<space id>", "parentContentId": "<parent id>"}`.
   Put a placeholder paragraph where each figure goes.
6. Pages that link to siblings need a second pass: create all pages first, then update them with
   the links.
7. Pages with figures also need a second pass, because an attachment needs an existing page:
   - Upload each prepared PNG with `createConfluenceAttachment` (prepare, upload with the returned
     curl command, then take the `fileId`; see HTML_DIALECT.md → Images and Attachments). **Never
     print the prepare response or the raw upload response**: they contain a short-lived bearer
     token. Run the `uploadCommand` with `-sS -o <file in $TMPDIR>` and print only `title`, `id`
     and `fileId` from the saved JSON. The upload is a `curl` to an Atlassian host: in auto mode, if
     it is denied, re-run it with the host named in the violation (it is also in `uploadCommand`) in
     `allowed_domains`.
   - Update the page with the `media-single` figures (collection `contentId-<page id>`), following
     HTML_DIALECT.md → Update Mechanics: fetch the draft first (`draft: true`,
     `detail: "full"`), use its `snapshotToken`, and swap each placeholder in one update (for
     example `replaceNode` edits on the placeholders' `localId`s, or a full `body`).
8. Fetch the page again (`getConfluenceContent` with `content_format: "html"` and
   `detail: "full"`) and check that it rendered as intended: the figures (`media-single` nodes) and
   any Mermaid diagram are present.

### Sharing beyond the bioinformatics team

Ask the user, before creating the page, whether it needs to be seen by anyone outside the
bioinformatics team (other departments, external collaborators, anyone without access to the
space). Don't assume either way.

- **No** → the normal page link is enough. Don't enable a public link.
- **Yes** → once the page is **final** (after any figure or sibling-link updates, so the link
  never goes live on a page with placeholders), enable its public link:
  1. Re-read the page body, and look at every attached figure, for anything that shouldn't be
     public (the §2 rules apply even more strictly). If you find anything, don't enable the link:
     tell the user.
  2. Remind the user that **anyone with the link can read the page without signing in**, and that
     this skill sets no expiry on it: it stays valid until someone turns it off (the 3-month limit
     in §1–§8 is for DNAnexus links only). Show them the page URL, and get a short confirmation
     now that the page is final. Agreement given in the
     "Ask before publishing" step, before the page existed, doesn't count.
  3. `executeWrite` → `enableConfluencePublicLink` with
     `inputs={"contentId":"<page id>"}`.
  4. Confirm with `executeRead` → `getConfluencePublicLinkStatus` (same input). Take the public
     URL from `publicLinkUrl`, a relative `/wiki/external/…` path (checked 2026-12-21), and prefix it
     with `https://cuhbioinformatics.atlassian.net`. If neither call returns a URL, report that
     instead of guessing one.

The public link covers that page only, not its children or parent. A public link is per page, so
repeat it for each page that needs one.

Public links are turned off with `disableConfluencePublicLink` (`executeDestructive`),
only when the user asks.

### Report (Confluence)

Give the links first, then the rest:
- the normal page URL (`{baseUrl}/spaces/<key>/pages/{id}`) for the team;
- the **public link**, labelled as such, if one was enabled (say clearly that anyone with it can
  read the page, that it has no expiry until it is disabled, and that it's separate from the
  normal link);
- where the page sits (parent/folder, and any folders or parent pages that were created);
- the page ID.

## Never

- Never use a DNAnexus login other than the agent account, or a project other than the pages
  project.
- Never enable a Confluence public link without the user's agreement, or for a page that wasn't
  asked to be shared beyond the team.
- Never publish Confluence content outside SR (or another space the user names), and never into
  `DV`, even if named: use `confluence-docs`.
- Never move, rename or delete existing content in the target space.
- Never print, echo or copy `$DNANEXUS_API_TOKEN`, or anything under `~/.dnanexus_config`.
- Never publish a file you haven't read in full.
- Never make a DNAnexus link longer than 3 months.
- Never delete anything except a DNAnexus file the user has asked you to take down (§8).

## Background (recorded before rollout)

1. **Pages project.** `003_261211_egg_artifacts` (`project-JGK2v1j4ZzZkfVZFPqzbbzZj`), created
   2026-12-11. Checked with `dx describe`:
   - `protected: false`;
   - `downloadRestricted: false`;
   - `containsPHI: false`;
   - `org-emee_1` has `CONTRIBUTE`, so the agent account can upload, make links and delete;
   - one person has `ADMINISTER`.

   Points considered and decided before rollout on 2026-12-12:
   - **Lifetime.** `003_` projects are disposable scratch space with their own archive and delete
     lifecycle. A file that is archived or deleted breaks its link, so 3-month links need a
     lifecycle longer than 3 months; otherwise move to a `004_` project.
   - **Retention.** Nothing deletes old pages.
   - **`protected`.** Leave it `false` if the agent account should do take-downs.
2. **IG.** The content rules in §2 are carried over from the publish-html design (no patient or
   per-sample variant data), and apply to links that open from any network.
3. **Org link cap.** The org policy `maximumPreauthenticatedDuration` may cap the 3 months. It
   isn't visible to a member account. 90-day links were made without error on 2026-12-11, but
   the API may shorten a link silently. Check that one still works after a month.
4. **First-use checks.** On the first real publish, check that:
   - the `?inline` link renders in a browser;
   - a PDF opens in the browser;
   - `--days 91` is refused;
   - `dx whoami` showing a personal login stops the skill;
   - a take-down makes the link return 404 within a minute or two.
