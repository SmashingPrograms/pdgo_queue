"""Save metadata for 100 single-song 1925 items with artwork.

Run with Python 3. Output is downloads/test_1925_metadata/<identifier>.json.
Only metadata is requested. Classification is conservative and metadata-based,
so mislabeled audio or an incorrectly described image still needs human review.
"""

from concurrent.futures import ThreadPoolExecutor

import json
import re
import sys
import time
import unicodedata
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import urlopen

QUERY = 'collection:78rpm AND year:1925'
OUTPUT = Path(__file__).resolve().parent / "downloads" / "test_1925_metadata"
LIMIT = 100
AUDIO = {".mp3", ".flac", ".wav", ".ogg", ".m4a", ".aiff", ".aif", ".wma"}
IMAGES = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}


def fetch_json(url):
    for attempt in range(3):
        try:
            with urlopen(url, timeout=60) as response:
                return json.load(response)
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def song_name(value):
    # Remove explicit transfer labels, preserving the actual song words.
    value = unicodedata.normalize("NFKC", value).casefold()
    value = re.sub(
        r"\b(?:raw(?:\s*@\s*\d+)?|cleaned(?:[- ]up)?|"
        r"unprocessed|processed|noise[- ]reduced)\b", "", value
    )
    return re.sub(r"[^\w]", "", value)


def classify(document):
    files = document.get("files", [])
    by_name = {file["name"]: file for file in files}

    def source(file):
        visited = set()
        while file.get("original") in by_name:
            if file["name"] in visited:
                return None
            visited.add(file["name"])
            file = by_name[file["original"]]
        return file

    audio = [file for file in files
             if Path(file["name"]).suffix.lower() in AUDIO]
    if not audio or not any(file["name"].lower().endswith(".mp3") for file in audio):
        return False, "No audio with MP3"

    artwork = []
    for file in files:
        name = file["name"].lower()
        root = source(file)
        if (Path(name).suffix in IMAGES
                and "thumb" not in name
                and "spectrogram" not in name
                and file.get("format") not in {"Item Tile", "JPEG Thumb", "Spectrogram"}
                and root is not None
                and Path(root["name"]).suffix.lower() in IMAGES):
            artwork.append(file)
    if not artwork:
        return False, "No independent artwork or record scan"

    roots = {}
    for file in audio:
        root = source(file)
        if root is None:
            return False, "Ambiguous derivative chain"
        roots[root["name"]] = root

    names = set()
    for file in roots.values():
        title = file.get("title")
        if not isinstance(title, str) or not title.strip():
            title = Path(file["name"]).stem
            # Common naming convention is artist - song or song - artist.
            # Match the shared song portion only when it is identical.
        names.add(song_name(title))

    if len(names) == 1 and "" not in names:
        return True, "One source title"

    # A raw transfer may omit the artist that prefixes the cleaned transfer.
    # Require exact matching segments, never fuzzy substring similarity.
    segments = []
    for file in roots.values():
        title = file.get("title") or Path(file["name"]).stem
        segments.append({song_name(part) for part in re.split(r"\s+-\s+", title)})
    common = set.intersection(*segments) - {""}
    item_title = document.get("metadata", {}).get("title", "")
    title_parts = {song_name(part) for part in re.split(r"\s+-\s+", item_title)}
    if common & title_parts:
        return True, "Same song with alternate transfer labels"
    return False, "Multiple or ambiguous song titles"


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    accepted = set()
    page = 1
    while len(accepted) < LIMIT:
        parameters = urlencode({
            "q": QUERY, "fl[]": "identifier", "sort[]": "downloads desc",
            "rows": 100, "page": page, "output": "json",
        })
        result = fetch_json("https://archive.org/advancedsearch.php?" + parameters)
        documents = result["response"]["docs"]
        if not documents:
            raise RuntimeError(f"Only {len(accepted)} qualifying items found.")

        def load(entry):
            identifier = entry["identifier"]
            destination = OUTPUT / (identifier + ".json")
            try:
                if not re.fullmatch(r"[A-Za-z0-9_.-]+", identifier):
                    raise ValueError("Unsafe identifier")
                if destination.exists():
                    return json.loads(destination.read_text(encoding="utf-8"))
                return fetch_json("https://archive.org/metadata/" + quote(identifier))
            except (OSError, ValueError) as error:
                return error

        with ThreadPoolExecutor(max_workers=4) as pool:
            candidates = list(pool.map(load, documents))

        for entry, document in zip(documents, candidates):
            identifier = entry["identifier"]
            if identifier in accepted:
                continue
            if not re.fullmatch(r"[A-Za-z0-9_.-]+", identifier):
                continue
            destination = OUTPUT / (identifier + ".json")
            try:
                if isinstance(document, Exception):
                    raise document
                if document.get("metadata", {}).get("identifier") != identifier:
                    raise ValueError("Metadata identifier mismatch")
                valid, reason = classify(document)
                if not valid:
                    print(f"Skip {identifier}: {reason}", flush=True)
                    continue
                temporary = destination.with_suffix(".json.part")
                temporary.write_text(
                    json.dumps(document, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
                temporary.replace(destination)
                accepted.add(identifier)
                print(f"{len(accepted)}/{LIMIT}: {identifier}", flush=True)
            except (OSError, ValueError) as error:
                print(f"Skip {identifier}: {error}", file=sys.stderr, flush=True)
            if len(accepted) == LIMIT:
                break
        page += 1
    print(f"Saved {len(accepted)} item metadata files to {OUTPUT}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        sys.exit(str(error))
