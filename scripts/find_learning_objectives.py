#!/usr/bin/env python3
"""Find likely learning objectives/outcomes in extracted lecture text."""

from __future__ import annotations

import argparse
import pathlib
import re
import sys


HEADINGS = (
    "learning objectives",
    "learning outcomes",
    "what you will be able to do",
    "by the end of this session",
)


def normalize_line(line: str) -> str:
    return " ".join(line.strip().split())


def is_heading(line: str) -> bool:
    low = line.lower()
    return any(h in low for h in HEADINGS)


def looks_like_objective(line: str) -> bool:
    low = line.lower()
    if len(line) < 8:
        return False
    starts = (
        "analyze", "analyse", "apply", "assess", "compare", "define",
        "describe", "distinguish", "evaluate", "explain", "identify",
        "outline", "recognise", "recognize", "understand", "use",
        "generate", "show", "reason",
    )
    line_no_num = re.sub(r"^\s*(?:\d+[\).]?|[-•*])\s*", "", low)
    return any(re.match(rf"^{re.escape(start)}\b", line_no_num) for start in starts)


def is_number_marker(line: str) -> bool:
    return bool(re.fullmatch(r"\d+[\).]?", line.strip()))


def collect_objectives(text: str) -> list[str]:
    lines = [normalize_line(l) for l in text.splitlines()]
    lines = [l for l in lines if l]
    objectives: list[str] = []

    for i, line in enumerate(lines):
        if not is_heading(line):
            continue
        window = lines[i + 1 : i + 35]
        current = ""
        for item in window:
            if re.match(r"^(agenda|key principle|today|framework|definition|these analytical skills|--- slide)\b", item, re.I):
                if current:
                    objectives.append(current)
                break
            if is_number_marker(item):
                if current:
                    objectives.append(current)
                    current = ""
                continue
            if looks_like_objective(item):
                if current:
                    objectives.append(current)
                current = re.sub(r"^\s*(?:\d+[\).]?|[-•*])\s*", "", item)
            elif current and not is_heading(item):
                if not is_number_marker(item) and (looks_like_objective(current + " " + item) or len(item.split()) < 14):
                    current += " " + item
        if current:
            objectives.append(current)

    if not objectives:
        for line in lines:
            if looks_like_objective(line):
                objectives.append(re.sub(r"^\s*(?:\d+[\).]?|[-•*])\s*", "", line))

    deduped: list[str] = []
    seen: set[str] = set()
    for objective in objectives:
        objective = normalize_line(objective)
        key = objective.lower()
        if key not in seen:
            seen.add(key)
            deduped.append(objective)
    return deduped


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=pathlib.Path)
    parser.add_argument("-o", "--output", type=pathlib.Path)
    args = parser.parse_args()

    text = args.input.read_text(encoding="utf-8", errors="ignore")
    objectives = collect_objectives(text)
    output = "\n".join(f"{idx}. {obj}" for idx, obj in enumerate(objectives, start=1)) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
