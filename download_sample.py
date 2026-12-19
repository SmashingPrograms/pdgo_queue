"""Download the Southern Rose sample's metadata, record scan, and MP3."""

import json
import shutil
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import urlopen

ITEM = "78_southern-rose_paul-whiteman-and-his-orchestra-b-mayerl_gbia7025280a"
OUTPUT = Path(__file__).resolve().parent / "downloads" / ITEM


def download(url, destination):
    """Replace a destination only after its download finishes."""
    temporary = destination.with_name(destination.name + ".part")
    try:
        with urlopen(url, timeout=60) as response, temporary.open("wb") as output:
            shutil.copyfileobj(response, output)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Saved {destination}")


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    metadata_path = OUTPUT / "metadata.json"
    download(f"https://archive.org/metadata/{ITEM}", metadata_path)
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    files = metadata.get("files", [])

    image = next((file for file in files if file["name"] == f"{ITEM}.jpg"), None)
    mp3 = next((file for file in files if file["name"].lower().endswith(".mp3")), None)
    if image is None or mp3 is None:
        raise ValueError("The Archive item is missing the expected record JPEG or MP3.")

    for file in (image, mp3):
        name = file["name"]
        url = f"https://archive.org/download/{ITEM}/{quote(name, safe='')}"
        download(url, OUTPUT / Path(name).name)


if __name__ == "__main__":
    try:
        main()
    except (OSError, URLError, ValueError) as error:
        print(f"Download failed: {error}", file=sys.stderr)
        sys.exit(1)
