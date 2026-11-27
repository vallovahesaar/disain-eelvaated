"""Build _site/ from public/ + every non-expired preview release. Expired releases are deleted.
Release notes format (written by _tools/share/share.ps1 in the design repo):
    site: kodu
    expires: 2026-12-04T10:00:00Z
    created: 2026-11-27T10:00:00Z
"""
import datetime, json, os, pathlib, re, shutil, subprocess, zipfile

REPO = os.environ["GITHUB_REPOSITORY"]
NOW = datetime.datetime.now(datetime.timezone.utc)


def gh(*args):
    return subprocess.run(["gh", *args, "--repo", REPO], check=True, capture_output=True, text=True).stdout


out = pathlib.Path("_site")
shutil.rmtree(out, ignore_errors=True)
shutil.copytree("public", out)
(out / "p").mkdir(exist_ok=True)

releases = json.loads(gh("release", "list", "--limit", "500", "--json", "tagName,isDraft"))
active, removed = [], []
for rel in releases:
    tag = rel["tagName"]
    if rel["isDraft"]:
        continue
    body = json.loads(gh("release", "view", tag, "--json", "body"))["body"] or ""
    m = re.search(r"^expires:\s*(\S+)", body, re.M)
    expires = datetime.datetime.fromisoformat(m.group(1).replace("Z", "+00:00")) if m else None
    if expires is not None and expires <= NOW:
        gh("release", "delete", tag, "--yes", "--cleanup-tag")
        removed.append(tag)
        continue
    dl = pathlib.Path("_dl") / tag
    dl.mkdir(parents=True, exist_ok=True)
    gh("release", "download", tag, "--pattern", "*.zip", "--dir", str(dl), "--clobber")
    dest = out / "p" / tag
    dest.mkdir(parents=True, exist_ok=True)
    for z in dl.glob("*.zip"):
        with zipfile.ZipFile(z) as zf:
            zf.extractall(dest)
    active.append(tag)

print(f"active previews ({len(active)}): {', '.join(active) or '-'}")
print(f"expired and removed ({len(removed)}): {', '.join(removed) or '-'}")
