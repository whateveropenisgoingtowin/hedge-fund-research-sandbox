#!/usr/bin/env python3
"""Check local exercise inputs offline. Pass --out to create a private materials folder."""

import argparse
import codecs
import gzip
import hashlib
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path
import stat
import sys
import zlib

from hfr import ROOT, check, match, publish, sha


S1 = "ANT_20261026_S1.txt"
S1A3 = "ANT_20261117_S1A3.txt"
NOTE = "ANT_roadshow_note.txt"
CHUNK = 256 * 1024
LIMIT = 10 * 1024 * 1024
HTML_BYTES = 14_896_161
HTML_SHA256 = "f829ba702267c3c054c7b2ef596891455dfa4ee1052308990999ef6d1ed3f049"


def read_small(path):
    info = path.lstat()
    check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= LIMIT,
          f"Expected a regular, unlinked file of at most 10 MiB at {path}")
    with path.open("rb") as source:
        check(os.path.samestat(info, os.fstat(source.fileno())), f"File changed at {path}")
        data = bytearray()
        for block in iter(lambda: source.read(CHUNK), b""):
            check(len(data) + len(block) <= info.st_size, f"File grew at {path}")
            data.extend(block)
    check(len(data) == info.st_size, f"File changed at {path}")
    return bytes(data)


class FilingText(HTMLParser):
    """Reproduce the November snapshot's line and page breaks."""

    breaks = {"div", "br", "p", "tr", "table"}

    def __init__(self):
        super().__init__()
        self.lines = []
        self.parts = []
        self.active = False
        self.page = 0

    def flush(self):
        line = " ".join("".join(self.parts).split()).strip(" |")
        self.parts.clear()
        if line:
            self.lines.append(line)

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.active = True
        if tag in self.breaks:
            self.flush()
        if tag in {"th", "td"}:
            self.parts.append(" | ")
        if tag == "div":
            style = dict(attrs).get("style") or ""
            if "--justify:justify" in style and "margin:10px auto" in style:
                self.page += 1
                self.lines.append(f"---- SEC document page {self.page:03d} ----")

    def handle_endtag(self, tag):
        if tag in self.breaks:
            self.flush()
        if tag == "body":
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.parts.append(data)


def november(data):
    if not data.startswith(b"\x1f\x8b"):
        return data  # Already extracted text, checked against the manifest below.
    parser = FilingText()
    decoder = codecs.getincrementaldecoder("utf-8")()
    digest = hashlib.sha256()
    size = 0
    with gzip.GzipFile(fileobj=io.BytesIO(data), mode="rb") as source:
        for block in iter(lambda: source.read(CHUNK), b""):
            size += len(block)
            check(size <= HTML_BYTES, "Expanded input exceeds the November HTML size")
            digest.update(block)
            parser.feed(decoder.decode(block))
    check(size == HTML_BYTES and digest.hexdigest() == HTML_SHA256,
          f"Unexpected November HTML. Got {size} bytes, SHA-256 {digest.hexdigest()}")
    parser.feed(decoder.decode(b"", final=True))
    parser.close()
    parser.flush()
    return ("\n".join(parser.lines) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("01", "02"))
    parser.add_argument("--s1", type=Path, required=True, help="exact October Markdown or text")
    parser.add_argument("--s1a3", type=Path, help="November .htm.gz or exact text for case 02")
    parser.add_argument("--roadshow-note", type=Path, help="optional byte-identical copy of the bundled case 02 note")
    parser.add_argument("--out", type=Path, help="new directory outside this repository")
    args = parser.parse_args()
    if args.case == "02":
        check(args.s1a3, "Case 02 needs --s1a3")
    else:
        check(not (args.s1a3 or args.roadshow_note), "Case 01 only uses --s1")
    if args.out:
        check(ROOT not in args.out.resolve().parents and not os.path.lexists(args.out),
              "Choose a new --out directory outside the repository")

    manifest = json.loads(read_small(ROOT / "cases" / "manifest.json"))
    check(manifest["version"] == 1, "Unsupported manifest")
    specs = manifest["cases"][args.case]["materials"]
    files = {S1: read_small(args.s1)}
    if args.case == "02":
        files[S1A3] = november(read_small(args.s1a3))
        files[NOTE] = read_small(args.roadshow_note or ROOT / "cases" / "materials" / NOTE)
    check(files.keys() == specs.keys(), "Unexpected materials in case manifest")
    for name, data in files.items():
        match(name, data, specs[name])
    if args.out:
        publish(args.out, files)
        for name in files:
            match(name, read_small(args.out / name), specs[name])
    for name, data in files.items():
        print(f"{name}  {len(data)} bytes  SHA-256 {sha(data)}")
    print(f"Verified case {args.case}", args.out or "(check only)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, EOFError, zlib.error) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)
