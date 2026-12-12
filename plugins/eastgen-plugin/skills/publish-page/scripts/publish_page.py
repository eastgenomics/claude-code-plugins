"""Publish one HTML or PDF file to the team's DNAnexus pages project and print a link to it.

The file is uploaded under a human-friendly name with a short content hash appended, for example
``run-qc-summary-3f9a1c.html``. The script waits for it to close, makes a pre-authenticated
download link with ``?inline`` appended so the browser shows the file, and prints one JSON
object. The link lasts 3 months (90 days) by default, which is also the longest allowed.
Everything happens in one process, so ``dx`` start-up is paid once.

Run it with the Python that ``dx`` uses, so dxpy and the DNAnexus login are the same::

    "$(sed -n '1s/^#!//p' "$(command -v dx)")" publish_page.py page.html

Exit status: 0 on success; 1 if a check fails or DNAnexus refuses (one ``ERROR:`` line on
stderr, no traceback); 2 for bad arguments.
"""

import argparse
import datetime
import hashlib
import json
import re
import sys
import time
from pathlib import Path

PAGES_PROJECT = "project-JGK2v1j4ZzZkfVZFPqzbbzZj"  # 003_261211_egg_artifacts
MAX_BYTES = 20 * 1024 * 1024
MAX_DAYS = 90  # 3 months: the default and the longest link allowed
MEDIA_TYPES = {".html": "text/html", ".pdf": "application/pdf"}
ALLOWED_LEVELS = {"UPLOAD", "CONTRIBUTE"}  # never ADMINISTER
HASH_CHARS = 6
SLUG_MAX = 60


class PublishError(Exception):
    """A check failed or DNAnexus refused; the message is safe to print."""


def published_name(path: Path, body: bytes) -> str:
    """Return ``<slug>-<hash>.<ext>`` for ``path``.

    The slug is the file's stem in lower case, with every run of characters outside
    ``[a-z0-9._]`` turned into one ``-``, trimmed, and cut to 60 characters. The hash is the
    first six hex characters of the SHA-256 of ``body``, so different content rarely shares a
    name, and publishing the same file twice gives the same name. :func:`publish` compares the
    full SHA-256 before it reuses a file.
    """
    slug = re.sub(r"[^a-z0-9._]+", "-", path.stem.lower()).strip("-.")[:SLUG_MAX].rstrip("-.")
    digest = hashlib.sha256(body).hexdigest()[:HASH_CHARS]
    return f"{slug or 'page'}-{digest}{path.suffix.lower()}"


def read_page(path: Path) -> bytes:
    """Return the bytes of ``path`` after checking its type and size.

    Raise :class:`PublishError` unless the name ends in ``.html`` or ``.pdf`` (in any case) and
    the file is non-empty and at most 20 MiB.
    """
    if path.suffix.lower() not in MEDIA_TYPES:
        raise PublishError(f"only .html or .pdf files can be published: {path.name}")
    try:
        with path.open("rb") as handle:
            body = handle.read(MAX_BYTES + 1)  # bounded even if the file grows while it is read
    except OSError as err:
        raise PublishError(f"cannot read {path.name}: {err.strerror}") from err
    if len(body) > MAX_BYTES:
        raise PublishError(f"{path.name} is over the {MAX_BYTES}-byte limit")
    if not body:
        raise PublishError(f"{path.name} is empty")
    return body


def check_access(dxpy, project: str) -> str:
    """Return the DNAnexus user ID after checking its access to ``project``.

    Raise :class:`PublishError` if the access level is not UPLOAD or CONTRIBUTE (an account
    that administers the project is refused), or if the project restricts downloads, so no
    link could be made.
    """
    user = dxpy.api.system_whoami()["id"]
    desc = dxpy.api.project_describe(project, {"fields": {"level": True, "downloadRestricted": True}})
    if desc.get("level") not in ALLOWED_LEVELS:
        raise PublishError(f"{user} has {desc.get('level')} on {project}; expected UPLOAD or CONTRIBUTE")
    if desc.get("downloadRestricted"):
        raise PublishError(f"{project} restricts downloads, so no link can be made")
    return user


def wait_closed(dxfile, timeout: float = 120.0, interval: float = 0.25) -> None:
    """Return once ``dxfile`` is closed, checking every ``interval`` seconds.

    Raise :class:`PublishError` if it is not closed within ``timeout`` seconds.
    """
    deadline = time.monotonic() + timeout
    while dxfile.describe(fields={"state"})["state"] != "closed":
        if time.monotonic() > deadline:
            raise PublishError(f"{dxfile.get_id()} did not close within {timeout:.0f} s")
        time.sleep(interval)


def publish(path: Path, project: str, folder: str, days: int) -> dict:
    """Upload ``path`` to ``project:folder`` and return the result as a dict.

    The full SHA-256 of the content is stored on the uploaded file as the ``sha256`` property.
    If a closed file with the same published name is already in the folder and its ``sha256``
    property matches, it is the same content and is reused instead of uploaded again; any other
    file with that name is refused. The bytes uploaded are the ones that were checked and
    hashed. The link
    lasts ``days`` days and ends in ``?inline``. Raise :class:`PublishError` for a failed check.
    """
    import dxpy

    started = time.monotonic()
    body = read_page(path)
    name = published_name(path, body)
    sha256 = hashlib.sha256(body).hexdigest()
    user = check_access(dxpy, project)

    existing = dxpy.find_one_data_object(classname="file", name=name, project=project,
                                         folder=folder, recurse=False, state="closed",
                                         zero_ok=True, more_ok=True)
    if existing:
        dxfile = dxpy.DXFile(existing["id"], project=project)
        stored = (dxfile.describe(fields={"properties"}).get("properties") or {}).get("sha256")
        if stored != sha256:
            raise PublishError(f"a different file named {name} is already in {folder}; "
                               "rename the local file and publish again")
        reused = True
    else:
        dxfile = dxpy.upload_string(body, name=name, project=project, folder=folder,
                                    parents=True, media_type=MEDIA_TYPES[path.suffix.lower()],
                                    properties={"sha256": sha256}, wait_on_close=False)
        wait_closed(dxfile)
        reused = False

    url, _headers = dxfile.get_download_url(duration=days * 86400, preauthenticated=True,
                                            project=project, filename=name)
    if not url.startswith("https://dl.") or "/F/D/" not in url:
        raise PublishError("DNAnexus returned a link in an unexpected format")
    expires = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=days)
    return {
        "url": url + "?inline",
        "name": name,
        "file": f"{project}:{dxfile.get_id()}",
        "folder": folder,
        "reused_existing_file": reused,
        "expires": expires.strftime("%Y-%m-%d %H:%M UTC"),
        "published_by": user,
        "seconds": round(time.monotonic() - started, 2),
    }


def main(argv=None) -> int:
    """Parse the command line, publish the file, and print the result as one JSON line.

    Return 0 on success and 1 on any failure, printing ``ERROR: <message>`` on stderr. A
    DNAnexus API error is reported by its type only (its message may echo request data).
    """
    parser = argparse.ArgumentParser(description="Publish one HTML or PDF file to DNAnexus.")
    parser.add_argument("file", type=Path, help="the .html (default) or .pdf file to publish")
    parser.add_argument("--project", default=PAGES_PROJECT, help=argparse.SUPPRESS)  # tests only
    parser.add_argument("--days", type=int, default=MAX_DAYS,
                        help=f"link lifetime in days (1-{MAX_DAYS}, default {MAX_DAYS})")
    parser.add_argument("--dry-run", action="store_true",
                        help="check the file and print its published name; upload nothing")
    args = parser.parse_args(argv)
    if not 1 <= args.days <= MAX_DAYS:
        print(f"ERROR: --days must be between 1 and {MAX_DAYS}", file=sys.stderr)
        return 1
    folder = datetime.date.today().strftime("/pages/%Y-%m")
    try:
        if args.dry_run:
            print(json.dumps({"name": published_name(args.file, read_page(args.file)),
                              "folder": folder}))
            return 0
        result = publish(args.file, args.project, folder, args.days)
    except PublishError as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 1
    except Exception as err:  # noqa: BLE001 - dxpy raises many classes; show the type only
        print(f"ERROR: DNAnexus request failed: {type(err).__name__}", file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
