"""Fastest run-length decoder: bytes.translate splits the counts.

The input line is pairs of a lowercase letter and its repeat count
(a3b2c1 -> aaabbc), at most 100,000 pairs decoding to at most
1,000,000 letters, followed by one LF.  Instead of importing re
(loading it costs more CPU than decoding the whole line), two
C-speed translate passes separate the two halves of every pair:

* deleting digits and the LF leaves exactly the letters, in order;
* turning every letter (and the LF) into a space leaves the counts
  as whitespace-separated decimal tokens that split() + int() parse.

Each letter byte then repeats its count of times and one LF closes
the answer, byte-exact.  Reads the single /input/<id>.in file and
writes /output/<id>.out, honouring MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR when the local grader sets them.
"""

from os import environ, listdir

# Letters (and the trailing LF) become spaces, so split() yields
# exactly the count tokens.
_TO_SPACE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz\n", b"                           "
)

# One single-byte object per letter, indexed directly by the letter's
# byte value (97..122), so the hot loop does no subtraction and never
# rebuilds bytes([letter]).  On the kit's full-size example
# (100,000 pairs, 1,000,000 letters) this direct indexing measured
# ~19.5 ms per decode against ~20.3 ms for letter - 97 indexing and
# ~22.8 ms for a generator-fed join, so the list comprehension stays.
_SINGLE = [b""] * 97 + [
    b"a", b"b", b"c", b"d", b"e", b"f", b"g", b"h", b"i", b"j",
    b"k", b"l", b"m", b"n", b"o", b"p", b"q", b"r", b"s", b"t",
    b"u", b"v", b"w", b"x", b"y", b"z",
]


def main():
    input_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(input_dir)[0]
    with open(input_dir + "/" + name, "rb") as handle:
        data = handle.read()

    letters = data.translate(None, b"0123456789\n")
    counts = map(int, data.translate(_TO_SPACE).split())
    decoded = b"".join(
        [_SINGLE[letter] * count for letter, count in zip(letters, counts)]
    )

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(output_dir + "/" + out_name, "wb") as handle:
        handle.write(decoded)
        handle.write(b"\n")


if __name__ == "__main__":
    main()
