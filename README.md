# Fastest Run-Length Decoder in Python 3.13

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/Rapisterr/rle-decoder-py313-046114c8/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/Rapisterr/rle-decoder-py313-046114c8/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

An adaptive run-length decoder built for the
[make.fun bounty](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8):
it reads one line of letter/count pairs (such as `a3b2c1`) from the input
file and writes the decoded string (`aaabbc`) plus a newline to the output
file, using as little CPU time as possible.

When multi-digit counts are rare, stretches of one-digit pairs are viewed
as uint16 codes and expanded by joining prebuilt runs through a table
indexed by code, so no counts are parsed at all. When multi-digit counts
are dense, the counts are parsed in one pass by the C JSON scanner (the
line with letters turned into commas is a JSON array) and expanded with
`map(mul, letters, counts)`. Standard library only.

## Run

```sh
MAKEFUN_INPUT_DIR=/path/to/input MAKEFUN_OUTPUT_DIR=/path/to/output python3 main.py
```

The input directory holds one `<id>.in` file; the answer is written to
`<id>.out` in the output directory. With no input directory mounted, the
program reads stdin and writes stdout instead.
