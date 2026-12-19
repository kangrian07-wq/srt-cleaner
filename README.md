# srt-cleaner

Clean messy SRT subtitles in one command: sort cues by time, fix overlaps,
drop empty cues, renumber from 1, and optionally shift all timing.
Zero dependencies, Python 3.9+.

Auto-generated captions and hand-edited subtitle files often arrive out of
order, overlapping, or a few hundred milliseconds early. Players and editors
handle that badly. This fixes the file itself instead of your timeline.

## Try it in 1 minute

```bash
python3 srt_cleaner.py examples/messy.srt
```

Output:

```srt
1
00:00:01,000 --> 00:00:04,000
First line

2
00:00:04,000 --> 00:00:06,500
Second line
```

## Usage

```bash
python3 srt_cleaner.py in.srt -o out.srt          # clean and save
python3 srt_cleaner.py in.srt --shift-ms 500      # captions 0.5s later
python3 srt_cleaner.py in.srt --shift-ms -250     # captions 0.25s earlier
python3 srt_cleaner.py in.srt --min-gap-ms 120    # keep a gap between cues
cat in.srt | python3 srt_cleaner.py -             # stdin works too
```

As a library:

```python
from srt_cleaner import parse_srt, clean, render_srt
print(render_srt(clean(parse_srt(open("in.srt").read()), shift_ms=500)))
```

## Tests

```bash
python3 -m unittest -v
```

MIT licensed.
