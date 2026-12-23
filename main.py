# Fastest run-length decoder (Python 3.13, standard library only).
#
# Input:  one line of pairs, a lowercase letter then a positive decimal
#         count (a3b2c1), in the only file under the input directory.
# Output: the decoded string plus one LF, in the matching .out file.
#
# Two decoding paths, chosen by how many counts have two or more digits
# (a "99" in the letter/digit pattern of the line):
#
# * Few multi-digit counts: the stretches between them are pure
#   one-digit pairs, i.e. fixed two-byte records.  Viewing a stretch as
#   uint16 codes and joining prebuilt runs through a list indexed by
#   the code keeps the whole expansion in C loops (map + join), with
#   no count parsing at all.  The rare multi-digit pair is expanded
#   directly.
# * Many multi-digit counts: turning letters into commas makes the
#   counts a JSON array, which the C scanner in _json parses into a
#   list of ints in one pass; the letters come from a translate+split,
#   and map(mul, letters, counts) expands every run in C.
#
# Either way the answer is written with raw os.write/writev and the
# process exits with os._exit, so no interpreter shutdown work (module
# teardown, GC) is charged to the run.

from os import _exit, environ, listdir, open, read, write, writev

indir = environ.get("MAKEFUN_INPUT_DIR", "/input")
outdir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
try:
    name = listdir(indir)[0]
except Exception:
    name = None
if name is None:
    # No input directory mounted: fall back to stdin/stdout.
    data = read(0, 1048576)
    out_fd = 1
else:
    data = read(open(indir + "/" + name, 0), 1048576)
    out_fd = None
if data[-1:] != b"\n":
    data += b"\n"

# Pattern of the line: every letter becomes "a", every digit "9", so a
# multi-digit count shows up as "99" and the next pair as the next "a".
# Only a sample is patterned to pick the path, so the fallback path
# does not pay for patterning the whole line; the segment path below
# bails out to the fallback if the sample misjudged the line.
pattern_table = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz0123456789", b"a" * 26 + b"9" * 10
)
sample = data[:16384]
parts = None
if len(data) < 20000 or sample.translate(pattern_table).count(b"99") * 55 < len(sample):
    pat = data.translate(pattern_table)
    # Prebuilt runs indexed by the uint16 code letter + digit * 256.
    table = [None] * 14715
    for letter in range(97, 123):
        run = bytes((letter,))
        table[letter + 12544] = run
        table[letter + 12800] = run * 2
        table[letter + 13056] = run * 3
        table[letter + 13312] = run * 4
        table[letter + 13568] = run * 5
        table[letter + 13824] = run * 6
        table[letter + 14080] = run * 7
        table[letter + 14336] = run * 8
        table[letter + 14592] = run * 9
    parts = []
    append = parts.append
    view = memoryview(data)
    find = pat.find
    end = len(data) - 1
    pos = 0
    while True:
        i = find(b"99", pos)
        if i < 0:
            if pos < end:
                append(b"".join(map(table.__getitem__, view[pos:end].cast("H"))))
            break
        if i - 1 > pos:
            append(b"".join(map(table.__getitem__, view[pos:i - 1].cast("H"))))
        j = find(b"a", i)
        if j < 0:
            j = end
        append(data[i - 1:i] * int(data[i:j]))
        pos = j
        if len(parts) > 12000 and pos * 2 < end:
            # The sample misjudged: multi-digit counts are dense, so
            # abandon the segment path and take the fallback below.
            parts = None
            break
    if parts is not None:
        parts.append(b"\n")
if parts is None:
    from _json import make_scanner
    from operator import mul

    class Context:
        object_hook = None
        object_pairs_hook = None
        parse_float = float
        parse_int = int
        parse_constant = float
        strict = True
        memo = {}

    counts = make_scanner(Context())(
        "["
        + data.translate(
            bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz\n", b"," * 26 + b"]")
        ).decode()[1:],
        0,
    )[0]
    letters = data.translate(bytes.maketrans(b"0123456789", b" " * 10)).split()
    parts = [b"".join(map(mul, letters, counts)), b"\n"]

if out_fd is None:
    out_fd = open(outdir + "/" + name[:-2] + "out", 577, 0o666)
if len(parts) <= 900:
    written = writev(out_fd, parts)
    total = sum(map(len, parts))
    if written < total:
        joined = b"".join(parts)
        while written < total:
            written += write(out_fd, joined[written:])
else:
    joined = b"".join(parts)
    written = write(out_fd, joined)
    while written < len(joined):
        written += write(out_fd, joined[written:])
_exit(0)
