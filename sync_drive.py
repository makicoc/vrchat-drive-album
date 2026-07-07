#!/usr/bin/env python3
import html
import io
import json
import os
import re
import shutil
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
IMAGES = SITE / "images"
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; DriveAlbumSync/1.0)"}


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def list_public_folder(folder_url: str):
    page = fetch(folder_url).decode("utf-8", errors="replace")
    pattern = re.compile(
        r'data-id="([^"]+)"[^>]*data-tooltip="([^"]+)\s+Image"', re.IGNORECASE
    )
    files = []
    seen = set()
    for file_id, name in pattern.findall(page):
        name = html.unescape(name)
        if file_id in seen or Path(name).suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        seen.add(file_id)
        files.append((name, file_id))
    files.sort(key=lambda value: value[0].lower())
    if not files:
        raise RuntimeError("No public images found. Confirm that the folder is shared with anyone who has the link.")
    return files


def convert_image(source: bytes, destination: Path):
    max_size = int(CONFIG.get("max_size", 2048))
    quality = int(CONFIG.get("jpeg_quality", 88))
    with Image.open(io.BytesIO(source)) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
        image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        image.save(destination, "JPEG", quality=quality, optimize=True, progressive=True)


def main():
    repository = os.environ.get("GITHUB_REPOSITORY", "YOUR_NAME/YOUR_REPO")
    owner, repo = repository.split("/", 1)
    base_url = f"https://{owner}.github.io/{repo}"
    files = list_public_folder(CONFIG["drive_folder_url"])

    if IMAGES.exists():
        shutil.rmtree(IMAGES)
    IMAGES.mkdir(parents=True, exist_ok=True)

    manifest = {"images": []}
    for index, (name, file_id) in enumerate(files, start=1):
        download_url = (
            "https://drive.usercontent.google.com/download?"
            + urllib.parse.urlencode({"id": file_id, "export": "download", "confirm": "t"})
        )
        output_name = f"{index:04d}.jpg"
        convert_image(fetch(download_url), IMAGES / output_name)
        manifest["images"].append(
            {"url": f"{base_url}/images/{output_name}", "caption": Path(name).stem}
        )
        print(f"Synced: {name} -> {output_name}")

    (SITE / "album.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Manifest: {base_url}/album.json")


if __name__ == "__main__":
    main()
