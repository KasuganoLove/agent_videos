"""Publish only the two original 1.0.0 players and their accompanying notices.

This is a release transfer, not the player build. The program reads temporary
Git objects from the same repository. No executable content is run. Rebuild
the film independently with tide-road/live/build.py.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
REPO = "KasuganoLove/agent_videos"
TAG = "tide-road-v1.0.0"
PLAYERS = ("The-Tide-Road-WebGL.html", "The-Tide-Road-Windows-x64.exe")
NOTICES = "THIRD-PARTY-NOTICES.txt"
CHECKSUMS = "SHA256SUMS.txt"
API = f"https://api.github.com/repos/{REPO}"


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checksums():
    entries = {}
    for line in (ROOT / "docs" / CHECKSUMS).read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        if not re.fullmatch("[0-9a-f]{64}", digest) or name in entries:
            raise ValueError("Invalid SHA-256 list")
        entries[name] = digest
    if set(entries) != {*PLAYERS, NOTICES}:
        raise ValueError("Unexpected downloads")
    entries[CHECKSUMS] = sha256(ROOT / "docs" / CHECKSUMS)
    entries["LICENSE.txt"] = sha256(ROOT / "LICENSE")
    return entries


def fetch_blob(part):
    oid, size = part
    if not re.fullmatch("[0-9a-f]{40}", oid) or not 0 < size <= 4_000_000:
        raise ValueError("Invalid part")
    request = Request(f"{API}/git/blobs/{oid}", headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github.raw+json",
        "User-Agent": "Tide-Road-release",
    })
    for delay in (1, 3, 9, 20, None):
        try:
            with urlopen(request, timeout=75) as response:
                data = response.read(size + 1)
            checksum = hashlib.sha1(f"blob {size}\0".encode() + data).hexdigest()
            if len(data) != size or checksum != oid:
                raise OSError(f"Git object changed or incomplete: {oid}")
            return data
        except HTTPError as exc:
            if delay is None or exc.code not in (403, 429, 500, 502, 503, 504):
                raise
            delay = max(delay, int(exc.headers.get("Retry-After", "0")))
        except (OSError, URLError):
            if delay is None:
                raise
        time.sleep(delay)


def stage(folder, expected, fetch=fetch_blob):
    spec = json.loads((ROOT / "releases" / f"{TAG}.json").read_text(encoding="utf8"))
    if spec["tag"] != TAG or set(spec["assets"]) != set(PLAYERS):
        raise ValueError("Wrong manifest")
    shutil.copyfile(ROOT / "docs" / "third-party.txt", folder / NOTICES)
    shutil.copyfile(ROOT / "docs" / CHECKSUMS, folder / CHECKSUMS)
    shutil.copyfile(ROOT / "LICENSE", folder / "LICENSE.txt")
    with ThreadPoolExecutor(max_workers=3) as workers:
        for name in PLAYERS:
            item = spec["assets"][name]
            parts = item["parts"]
            if item["sha256"] != expected[name] or not 1 <= len(parts) <= 300:
                raise ValueError(f"Invalid manifest for {name}")
            with (folder / name).open("wb") as output:
                for start in range(0, len(parts), 12):
                    for chunk in workers.map(fetch, parts[start:start + 12]):
                        output.write(chunk)
                    print(f"{name} {output.tell()}/{item['bytes']} bytes", flush=True)
                if output.tell() != item["bytes"]:
                    raise ValueError(f"Incorrect length for {name}")
    for name, digest in expected.items():
        if sha256(folder / name) != digest:
            raise ValueError(f"SHA-256 mismatch for {name}")
        print("Verified", name, digest, flush=True)


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True).strip()


def release():
    records = json.loads(gh("api", f"repos/{REPO}/releases?per_page=100"))
    return next((item for item in records if item["tag_name"] == TAG), None)


def new_draft(head):
    # Keep the creation response. A fresh draft can take time to appear in
    # the repository's release list, and creating it a second time is unsafe.
    notes = (ROOT / "releases" / f"{TAG}.md").read_text(encoding="utf8")
    return json.loads(gh("api", "--method", "POST", f"repos/{REPO}/releases",
                         "-f", f"tag_name={TAG}", "-f", f"target_commitish={head}",
                         "-f", "name=归潮公路 · 画中游 v1.0.0 / The Tide Road",
                         "-f", f"body={notes}", "-F", "draft=true"))


def verified_names(record, expected):
    done = set()
    for asset in record["assets"]:
        name = asset["name"]
        if (asset["state"] != "uploaded" or name not in expected
                or asset.get("digest") != "sha256:" + expected[name]):
            raise RuntimeError(f"Refusing to overwrite an unverified asset: {name}")
        done.add(name)
    return done


def publish():
    if os.environ.get("GITHUB_REPOSITORY") != REPO or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("Run from this repository's main branch")
    head = os.environ["GITHUB_SHA"]
    expected = checksums()
    current = release()
    present = verified_names(current, expected) if current else set()
    if current and not current["draft"]:
        if present != set(expected):
            raise RuntimeError("The published release differs from the original manifest")
        print("Verified existing release", current["html_url"])
        return

    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        stage(folder, expected)
        if current is None:
            current = new_draft(head)
        if (not current or current.get("tag_name") != TAG or not current["draft"]
                or current["target_commitish"] != head):
            raise RuntimeError("Release must be a draft for this exact commit")
        for name in expected:
            if name not in present:
                print("Uploading", name, flush=True)
                gh("release", "upload", TAG, "--repo", REPO, str(folder / name))
        endpoint = f"repos/{REPO}/releases/{current['id']}"
        draft = json.loads(gh("api", endpoint))
        if not draft["draft"] or verified_names(draft, expected) != set(expected):
            raise RuntimeError("The draft did not pass verification")
        final = json.loads(gh("api", "--method", "PATCH", endpoint, "-F", "draft=false"))
        if final["draft"] or verified_names(final, expected) != set(expected):
            raise RuntimeError("Check the published assets")
        print("Published", final["html_url"])


if __name__ == "__main__":
    publish()
