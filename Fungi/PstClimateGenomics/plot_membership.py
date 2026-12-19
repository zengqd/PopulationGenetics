#!/usr/bin/env python3
"""Plot precomputed group memberships; does not infer population structure."""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

COLORS = ("#267a8a", "#e4ae47", "#a46582", "#668652", "#6784c6")

def read_membership(path):
    groups = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as src:
        rows = csv.DictReader(src)
        if not {"sample", "group", "fraction"}.issubset(rows.fieldnames or []):
            raise ValueError("expected CSV columns: sample,group,fraction")
        for row in rows:
            sample, group, fraction = row["sample"].strip(), row["group"].strip(), float(row["fraction"])
            if not sample or not group or group in groups[sample]:
                raise ValueError("empty label or duplicate sample/group pair")
            if not math.isfinite(fraction) or not 0 <= fraction <= 1:
                raise ValueError("fractions must be finite and within [0,1]")
            groups[sample][group] = fraction
    if not groups:
        raise ValueError("no sample rows")
    labels = sorted({g for values in groups.values() for g in values})
    if not 2 <= len(labels) <= len(COLORS):
        raise ValueError("provide two to five groups")
    for values in groups.values():
        if set(values) != set(labels) or abs(math.fsum(values.values()) - 1) > 1e-6:
            raise ValueError("each sample must include all groups with fractions summing to 1")
    return groups, labels

def render(groups, labels, out):
    width, height = 720, 300
    svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg",
                            "viewBox": f"0 0 {width} {height}", "role": "img"})
    ET.SubElement(svg, "title").text = "Precomputed group membership"
    step = 620 / len(groups)
    for idx, values in enumerate(groups.values()):
        bottom = 220.0
        for label, color in zip(labels, COLORS):
            h = values[label] * 180
            bottom -= h
            ET.SubElement(svg, "rect", x=f"{50 + idx * step:.4f}", y=f"{bottom:.4f}",
                          width=f"{step:.4f}", height=f"{h:.4f}", fill=color)
    for idx, (label, color) in enumerate(zip(labels, COLORS)):
        x, y = 50, 234 + idx * 12
        ET.SubElement(svg, "rect", x=str(x), y=str(y), width="8", height="8", fill=color)
        ET.SubElement(svg, "text", x=str(x + 12), y=str(y + 8), **{"font-size": "10"}).text = label
    ET.ElementTree(svg).write(out, encoding="utf-8", xml_declaration=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        groups, labels = read_membership(args.input)
        if args.input.resolve() == args.output.resolve():
            raise ValueError("input and output paths must differ")
        render(groups, labels, args.output)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")

if __name__ == "__main__":
    main()
