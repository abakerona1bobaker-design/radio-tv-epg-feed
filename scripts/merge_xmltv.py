#!/usr/bin/env python3
"""Merge Broadcast Atlas with the local Al Jazeera/Shahid XMLTV guide safely."""

import argparse
import copy
import gzip
import os
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

DEFAULT_ATLAS_URL = "https://broadcastatlas.com/guide.xml.gz"


def parse_xml_bytes(data: bytes, label: str):
    root = ET.fromstring(data)
    if root.tag.lower() != "tv":
        raise ValueError(f"{label} is not an XMLTV <tv> document")
    channels = root.findall("channel")
    programmes = root.findall("programme")
    if not channels or not programmes:
        raise ValueError(f"{label} contains no usable channels or programmes")
    return root, channels, programmes


def load_local(path: Path):
    if not path.exists() or path.stat().st_size == 0:
        print(f"Local EPG output not available: {path}")
        return None
    try:
        return parse_xml_bytes(path.read_bytes(), "local EPG")
    except Exception as exc:
        print(f"WARNING: ignoring invalid local EPG output: {exc}")
        return None


def fetch_atlas(url: str):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "radio-tv-epg-feed/1.0 (+https://github.com/abakerona1bobaker-design/radio-tv-epg-feed)",
            "Accept": "application/xml, text/xml, */*",
            "Accept-Encoding": "identity",
        },
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        data = response.read(200 * 1024 * 1024 + 1)
    if len(data) > 200 * 1024 * 1024:
        raise ValueError("Broadcast Atlas response exceeded 200 MB")
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return parse_xml_bytes(data, "Broadcast Atlas")


def load_previous(path: Path):
    if not path.exists() or path.stat().st_size == 0:
        return 0
    try:
        root = ET.parse(path).getroot()
        return len(root.findall("programme")) if root.tag.lower() == "tv" else 0
    except Exception:
        return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--atlas-url", default=DEFAULT_ATLAS_URL)
    parser.add_argument("--local-guide", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, default=Path("public/guide.xml"))
    args = parser.parse_args()

    previous_count = load_previous(args.output)
    local_sources = []
    for local_path in args.local_guide:
        local_data = load_local(local_path)
        if local_data:
            local_sources.append((local_path.name, local_data))

    atlas = None
    try:
        atlas = fetch_atlas(args.atlas_url)
        print(f"Broadcast Atlas: {len(atlas[1])} channels, {len(atlas[2])} programmes")
    except Exception as exc:
        print(f"WARNING: Broadcast Atlas download failed: {exc}")

    if atlas is None and not local_sources:
        raise RuntimeError("No valid EPG source was available; existing guide was left untouched.")

    # Local schedules are inserted first so they take precedence for duplicate slots.
    sources = list(local_sources)
    if atlas:
        sources.append(("Broadcast Atlas", atlas))

    root = ET.Element("tv", {
        "generator-info-name": "radio-tv-epg-feed",
        "source-info-name": "Broadcast Atlas + Pluto TV + Al Jazeera + Shahid + beIN + regional EPG providers",
    })

    channel_by_id = {}
    programme_keys = set()
    programme_items = []

    for source_name, (_, channels, programmes) in sources:
        for channel in channels:
            channel_id = channel.get("id", "").strip()
            if not channel_id:
                continue
            if channel_id not in channel_by_id:
                channel_by_id[channel_id] = copy.deepcopy(channel)
            else:
                existing = channel_by_id[channel_id]
                existing_signatures = {
                    (child.tag, child.attrib.get("lang"), (child.text or "").strip())
                    for child in list(existing)
                }
                for child in list(channel):
                    signature = (child.tag, child.attrib.get("lang"), (child.text or "").strip())
                    if signature not in existing_signatures:
                        existing.append(copy.deepcopy(child))
                        existing_signatures.add(signature)

        for programme in programmes:
            channel_id = programme.get("channel", "").strip()
            start = programme.get("start", "").strip()
            stop = programme.get("stop", "").strip()
            if not channel_id or not start or not stop:
                continue
            key = (channel_id, start, stop)
            if key in programme_keys:
                continue
            programme_keys.add(key)
            programme_items.append(copy.deepcopy(programme))

    for channel_id in sorted(channel_by_id):
        root.append(channel_by_id[channel_id])

    programme_items.sort(key=lambda item: (item.get("start", ""), item.get("channel", "")))
    root.extend(programme_items)

    channel_count = len(channel_by_id)
    programme_count = len(programme_items)
    if channel_count < 1 or programme_count < 100:
        raise RuntimeError(
            f"Refusing to publish suspiciously small guide: {channel_count} channels, "
            f"{programme_count} programmes. Existing guide was left untouched."
        )
    if previous_count and programme_count < max(100, int(previous_count * 0.25)):
        raise RuntimeError(
            f"Refusing to replace previous guide ({previous_count} programmes) with "
            f"only {programme_count}; likely source outage. Existing guide was left untouched."
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    fd, temp_name = tempfile.mkstemp(prefix="guide-", suffix=".xml", dir=str(args.output.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(xml_bytes)
        os.replace(temp_name, args.output)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)

    print(
        f"Published {args.output}: {channel_count} channels, "
        f"{programme_count} programmes. Sources: "
        + ", ".join(name for name, _ in sources)
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
