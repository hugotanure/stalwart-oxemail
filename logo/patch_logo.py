#!/usr/bin/env python3
"""Replace Stalwart's built-in logo with oxemail's inside the stalwart binary.

Stalwart 1.0.1 embeds its logo as the constant DEFAULT_LOGO_BASE64 (crates/common/src/lib.rs) and attaches it
to every calendar invitation (iMIP) and alarm e-mail it sends. Only the enterprise edition can configure
another logo. This script swaps the bytes of that constant in the compiled binary, which needs no rebuild:

- The constant is 4302 bytes: a 3144-byte PNG in base64, in lines of 76 characters joined by CRLF.
- The new PNG is padded to exactly 3144 bytes with an ancillary chunk, which decoders skip. Its base64 then has
  the same length and line layout, so the &str length compiled into the code stays valid.

Usage: patch_logo.py <stalwart binary> <new logo.png>
It refuses unless the original constant appears exactly once with the known SHA-256, and it verifies the result.
"""

import base64
import hashlib
import struct
import sys
import zlib

ORIGINAL_SHA256 = "78b68bb580ca65864033ad3356043d4bd223e74b1a254659efbf3df96273834e"
ORIGINAL_PREFIX = b"iVBORw0KGgoAAAANSUhEUgAAAMgAAAAn"
LITERAL_LENGTH = 4302
PNG_LENGTH = 3144
LINE_LENGTH = 76
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHUNK_OVERHEAD = 12  # length, type and CRC
PADDING_KEYWORD = b"Comment\x00"


def fail(message):
    sys.exit(f"patch_logo: {message}")


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def padded_png(png):
    """The PNG with a tEXt chunk before IEND, so that it is exactly PNG_LENGTH bytes."""
    if not png.startswith(PNG_SIGNATURE):
        fail("the new logo is not a PNG")
    iend = png.rfind(b"IEND")
    if iend < 4 or len(png) != iend + 8:
        fail("the new logo does not end with an IEND chunk")
    head = png[: iend - 4]
    tail = png[iend - 4 :]
    room = PNG_LENGTH - len(png) - CHUNK_OVERHEAD - len(PADDING_KEYWORD)
    if room < 0:
        fail(f"the new logo has {len(png)} bytes; it must fit in {PNG_LENGTH - CHUNK_OVERHEAD - len(PADDING_KEYWORD)}")
    padded = head + chunk(b"tEXt", PADDING_KEYWORD + b" " * room) + tail
    assert len(padded) == PNG_LENGTH
    return padded


def as_literal(png):
    encoded = base64.b64encode(png)
    lines = [encoded[index : index + LINE_LENGTH] for index in range(0, len(encoded), LINE_LENGTH)]
    return b"\r\n".join(lines)


def main():
    if len(sys.argv) != 3:
        fail("usage: patch_logo.py <stalwart binary> <new logo.png>")
    binary_path, logo_path = sys.argv[1], sys.argv[2]
    with open(binary_path, "rb") as handle:
        binary = bytearray(handle.read())
    with open(logo_path, "rb") as handle:
        logo = handle.read()

    found = []
    start = binary.find(ORIGINAL_PREFIX)
    while start != -1:
        found.append(start)
        start = binary.find(ORIGINAL_PREFIX, start + 1)
    if len(found) != 1:
        fail(f"expected the original logo once in the binary, found {len(found)}")
    offset = found[0]
    original = bytes(binary[offset : offset + LITERAL_LENGTH])
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        fail("the logo constant differs from Stalwart 1.0.1's; check the upstream version before patching")

    replacement = as_literal(padded_png(logo))
    if len(replacement) != LITERAL_LENGTH:
        fail(f"the new constant has {len(replacement)} bytes instead of {LITERAL_LENGTH}")
    binary[offset : offset + LITERAL_LENGTH] = replacement

    if binary.count(replacement) != 1 or binary.find(ORIGINAL_PREFIX) != -1:
        fail("the patched binary does not hold exactly one copy of the new logo")
    decoded = base64.b64decode(replacement.replace(b"\r\n", b""))
    if not decoded.startswith(PNG_SIGNATURE) or len(decoded) != PNG_LENGTH:
        fail("the new constant does not decode to the padded PNG")

    with open(binary_path, "wb") as handle:
        handle.write(binary)
    print(f"patch_logo: replaced the logo at offset {offset} ({LITERAL_LENGTH} bytes)")


if __name__ == "__main__":
    main()
