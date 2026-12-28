#!/usr/bin/env python3
"""Build the offline reader from the exact archived input bytes."""

import argparse
import json
from pathlib import Path
import sys

from examples.worked import OCTOBER, NOVEMBER, REFERENCES
import hfr


# Four sources already in the archive stay in their own files.
# The loopback preview can render them locally without an extra public copy.
COMPANIONS = ("FY26_call.txt", "Goldman.txt", "FY27_call.txt", "Wells.txt")
ARCHIVE = "https://github.com/whateveropenisgoingtowin/hedge-fund-research-sandbox/blob/9ea90ee0e038fad22d75ab426b97af0908ceeec6/cases/materials/"


def payload(roadshow_note=None, *, local=False):
    catalog = hfr.ROOT / "cases"
    source = catalog / "materials"
    cases, files = {}, {}
    for key in ("01", "02"):
        spec = hfr.load_case(catalog, key)
        materials = hfr.import_materials(source, spec, roadshow_note if key == "02" else None)
        for name, data in materials.items():
            files[name] = data.decode("utf-8")
        samples = []
        for answer, criteria, first, *extra in (OCTOBER if key == "01" else NOVEMBER):
            comments = [list(x) for x in criteria.values()]
            comments.extend([[x["verdict"], x["quote"], x["reason"]] for x in [first, *extra]])
            samples.append(dict(answer=answer, comments=comments))
        hfr.check(len(samples) == len(spec["prompts"]), "Missing example turn")
        prompts = []
        for p in spec["prompts"]:
            data = hfr.read_file(catalog / key / p["file"])
            hfr.match(p["file"], data, {k: p[k] for k in ("bytes", "sha256")})
            prompts.append(data.decode("utf-8"))
        cases[key] = dict(samples=samples, case_sha256=hfr.sha(hfr.encode(spec)),
                          names=list(hfr.material_names(spec)), signatures=spec["materials"],
                          prompts=prompts)
    from examples import cisco, m4, field
    pdfs = {}
    for key, examples in (("CSCO", cisco.EXAMPLES), ("M4", m4.EXAMPLES),
                          ("FROG", field.teaching("FROG")), ("AGLT", field.teaching("AGLT"))):
        spec = hfr.load_case(catalog,key)
        raw = hfr.import_materials(source,spec)
        released, prompts, shown = [], [], []
        for p in spec["prompts"]:
            prompt = hfr.read_file(catalog/key/p["file"])
            hfr.match(p["file"], prompt, {k: p[k] for k in ("bytes","sha256")})
            prompts.append(prompt.decode("utf8"))
            for name in p["release"]:
                if name.endswith(".pdf"):
                    text = name[:-4] + ".txt"
                    hfr.check(text in p["release"], "PDF needs a text companion")
                    pdfs[text] = name
                else:
                    files[name] = raw[name].decode("utf8")
                    shown.append(name)
            released.append(list(shown))
        samples = [dict(answer=text,comments=comments) for text,comments in examples]
        if key in field.TEXT:
            for i, sample in enumerate(samples):
                sample.update(english=field.english(key,i))
        cases[key]=dict(samples=samples,case_sha256=hfr.sha(hfr.encode(spec)), names=shown,
                        signatures=spec["materials"],prompts=prompts,released=released)
    companions = {}
    if not local:
        for name in COMPANIONS:
            del files[name]
            companions[name] = ARCHIVE + name
    return dict(cases=cases, files=files, note=hfr.NOTE, refs=REFERENCES,
                pdfs=pdfs, companions=companions)


def build(roadshow_note=None, *, local=False):
    # Do not parse or transform filing text. The browser displays text nodes only.
    data = json.dumps(payload(roadshow_note, local=local), ensure_ascii=False, separators=(",", ":"))
    data = data.replace("<", r"\u003c").replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
    template = hfr.read_file(hfr.ROOT / "ui" / "desk.html").decode("utf-8")
    hfr.check(template.count("/*CASE_DATA*/") == 1, "Invalid template marker")
    return template.replace("/*CASE_DATA*/", data).encode("utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check an existing generated page")
    parser.add_argument("--roadshow-note", type=Path, help="optional matching local note, requires a private --out")
    parser.add_argument("--out", type=Path, help="private page outside the checkout")
    args = parser.parse_args(argv)
    if args.roadshow_note is not None:
        hfr.check(args.out, "Choose a private --out outside the repository")
    if args.out is not None:
        hfr.check_outside_repository(args.out)
    page = args.out if args.out is not None else hfr.ROOT / "index.html"
    html = build(args.roadshow_note, local=args.out is not None)
    if args.check:
        hfr.check(hfr.read_file(page) == html, "Page and source inputs differ")
    elif args.out is not None:
        hfr.write_new(page, html)
    else:
        hfr.check(not page.is_symlink(), "Refusing to overwrite a linked page")
        page.write_bytes(html)
    print(page.name, hfr.sha(html))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)
