#!/usr/bin/env python3
"""Post-process assets/isometric-calendar.svg:
- Remove bottom summary row (contributions count, stars, forks)
- Match Obsidian background (#0B0F14) and subtle rounded corners
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)


def clean(svg_path: Path) -> None:
    text = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(text)

    for child in list(root):
        if child.tag.endswith("}style") and child.text:
            child.text = re.sub(r"(\.fill-bg\s*\{\s*fill:\s*)#[0-9a-fA-F]{3,8}", r"\1#0B0F14", child.text)
        elif child.tag.endswith("}rect") and child.attrib.get("class") == "fill-bg":
            child.set("rx", "20")
            child.set("stroke", "#24303E")
            child.set("stroke-width", "1.5")
        elif child.tag.endswith("}g"):
            group_text = " ".join(t.strip() for t in child.itertext() if t.strip())
            if "contributions" in group_text:
                for sub in list(child):
                    y_attr = sub.attrib.get("y", "")
                    tr_attr = sub.attrib.get("transform", "")
                    is_top_date = y_attr.isdigit() and int(y_attr) < 100
                    if not is_top_date:
                        child.remove(sub)

    out = ET.tostring(root, encoding="unicode")
    # Re-validate well-formed XML
    ET.fromstring(out)
    svg_path.write_text(out + "\n", encoding="utf-8")
    print(f"Cleaned {svg_path} ({len(out.encode()) / 1024:.1f} KB)")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("assets/isometric-calendar.svg")
    clean(target)
