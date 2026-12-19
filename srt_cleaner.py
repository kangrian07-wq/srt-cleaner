#!/usr/bin/env python3
"""Clean messy SRT subtitle files.

Fixes the problems auto-generated or hand-edited SRT files usually have:
cues out of order, overlapping end times, empty cues, wrong numbering,
and a constant timing offset. Standard library only.
"""
import argparse, re, sys
from dataclasses import dataclass

TS = re.compile(r"(\d+):(\d{2}):(\d{2})[,.](\d{1,3})")

@dataclass
class Cue:
    start: int  # milliseconds
    end: int
    text: str

def parse_ts(s):
    m = TS.search(s)
    if not m:
        raise ValueError(f"bad timestamp: {s!r}")
    h, mi, sec, ms = m.groups()
    return ((int(h)*60 + int(mi))*60 + int(sec))*1000 + int(ms.ljust(3, "0"))

def fmt_ts(ms):
    ms = max(0, ms)
    h, ms = divmod(ms, 3600000); mi, ms = divmod(ms, 60000); sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{mi:02d}:{sec:02d},{ms:03d}"

def parse_srt(text):
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip()):
        lines = [l for l in block.split("\n")]
        timing = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if timing is None:
            continue
        start_s, end_s = lines[timing].split("-->", 1)
        body = "\n".join(lines[timing+1:]).strip()
        cues.append(Cue(parse_ts(start_s), parse_ts(end_s), body))
    return cues

def clean(cues, shift_ms=0, min_gap_ms=0, drop_empty=True):
    out = []
    for c in cues:
        text = c.text.strip()
        if drop_empty and not text:
            continue
        start = max(0, c.start + shift_ms)
        end = max(start + 1, c.end + shift_ms)
        out.append(Cue(start, end, text))
    out.sort(key=lambda c: (c.start, c.end))
    for prev, cur in zip(out, out[1:]):
        limit = cur.start - min_gap_ms
        if prev.end > limit:
            prev.end = max(prev.start + 1, limit)
    return out

def render_srt(cues):
    blocks = [f"{i}\n{fmt_ts(c.start)} --> {fmt_ts(c.end)}\n{c.text}"
              for i, c in enumerate(cues, 1)]
    return "\n\n".join(blocks) + ("\n" if blocks else "")

def main(argv=None):
    p = argparse.ArgumentParser(description="Clean an SRT file: sort, de-overlap, renumber.")
    p.add_argument("input", help="input .srt file, or - for stdin")
    p.add_argument("-o", "--output", help="output file (default: stdout)")
    p.add_argument("--shift-ms", type=int, default=0, help="shift all cues, e.g. 500 or -250")
    p.add_argument("--min-gap-ms", type=int, default=0, help="minimum gap between cues")
    a = p.parse_args(argv)
    text = sys.stdin.read() if a.input == "-" else open(a.input, encoding="utf-8-sig").read()
    result = render_srt(clean(parse_srt(text), a.shift_ms, a.min_gap_ms))
    if a.output:
        open(a.output, "w", encoding="utf-8").write(result)
    else:
        sys.stdout.write(result)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
