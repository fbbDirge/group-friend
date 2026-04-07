#!/usr/bin/env python3
"""
Parse plain-text group chat snippets into a small JSON summary.

Accepted line styles:
- 阿辉: 这消息不靠谱
- 阿辉：这消息不靠谱
- [12:01] 阿辉: 这消息不靠谱
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


LINE_RE = re.compile(
    r"^(?:\[[^\]]+\]\s*)?(?P<speaker>[^:：]{1,40})[:：]\s*(?P<message>.+?)\s*$"
)


def parse_chat(text: str) -> dict:
    speaker_counts: Counter[str] = Counter()
    samples: dict[str, list[str]] = defaultdict(list)

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        match = LINE_RE.match(line)
        if not match:
            continue
        speaker = match.group("speaker").strip()
        message = match.group("message").strip()
        if not speaker or not message:
            continue
        speaker_counts[speaker] += 1
        if len(samples[speaker]) < 5:
            samples[speaker].append(message)

    ordered = speaker_counts.most_common()
    return {
        "speakers": [
            {
                "name": speaker,
                "message_count": count,
                "sample_messages": samples[speaker],
            }
            for speaker, count in ordered
        ],
        "total_speakers": len(ordered),
        "total_messages": sum(speaker_counts.values()),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse group chat text into a compact JSON summary.")
    parser.add_argument("input", help="Path to a UTF-8 text file.")
    parser.add_argument("--output", help="Optional output path for JSON.")
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8-sig")
    parsed = parse_chat(text)
    payload = json.dumps(parsed, ensure_ascii=False, indent=2)

    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)


if __name__ == "__main__":
    main()
