#!/usr/bin/env python3
"""Build a safe, XMLTV-ID-mapped channel list for regional EPG collectors."""

import argparse
import copy
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PROVIDER_MAPS = [
    ("rotana.net", "rotana.net_ar.channels.xml"),
    ("roya-tv.com", "roya-tv.com.channels.xml"),
    ("elcinema.com", "elcinema.com_ar.channels.xml"),
    ("beinsports.com", "beinsports.com_mena-ar.channels.xml"),
    ("snrt.ma", "snrt.ma.channels.xml"),
    ("artonline.tv", "artonline.tv.channels.xml"),
    ("chada.ma", "chada.ma.channels.xml"),
]


def reserved_ids(path: Path) -> set[str]:
    if not path.exists() or path.stat().st_size == 0:
        return set()
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as error:
        print(f"WARNING: cannot read reserved channel list {path}: {error}")
        return set()
    return {
        (channel.get("id") or channel.get("xmltv_id") or "").strip()
        for channel in root.findall("channel")
        if (channel.get("id") or channel.get("xmltv_id") or "").strip()
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, default=Path(".epg-engine"))
    parser.add_argument("--local-guide", type=Path, default=Path("local-guide.xml"))
    parser.add_argument(
        "--existing-bein",
        type=Path,
        default=Path(".epg-engine/bein-mapped.channels.xml"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(".epg-engine/regional-mapped.channels.xml"),
    )
    args = parser.parse_args()

    reserved = reserved_ids(args.local_guide) | reserved_ids(args.existing_bein)
    seen: set[str] = set()
    output = ET.Element("channels")
    totals: dict[str, int] = {}
    skipped_reserved = 0
    skipped_duplicate = 0
    skipped_unmapped = 0

    for site, filename in PROVIDER_MAPS:
        path = args.engine / "sites" / site / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing regional channel map: {path}")
        source = ET.parse(path).getroot()
        accepted = 0
        for channel in source.findall("channel"):
            xmltv_id = (channel.get("xmltv_id") or "").strip()
            if not xmltv_id:
                skipped_unmapped += 1
                continue
            if xmltv_id in reserved:
                skipped_reserved += 1
                continue
            if xmltv_id in seen:
                skipped_duplicate += 1
                continue
            output.append(copy.deepcopy(channel))
            seen.add(xmltv_id)
            accepted += 1
        totals[site] = accepted

    if not output.findall("channel"):
        raise RuntimeError("No unique, mapped regional channels remain.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    tree = ET.ElementTree(output)
    ET.indent(tree, space="  ")
    tree.write(args.output, encoding="utf-8", xml_declaration=True)

    print("Regional mapped channels by provider:")
    for site, count in totals.items():
        print(f"  {site}: {count}")
    print(
        f"Total: {len(seen)} channels; skipped {skipped_reserved} already covered, "
        f"{skipped_duplicate} duplicate IDs, {skipped_unmapped} blank IDs."
    )
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)
