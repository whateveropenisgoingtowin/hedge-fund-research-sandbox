"""Synthetic two-turn fixture for the controller tests."""

import hfr


def fixture(base):
    catalog = base / "toy"
    materials = base / "materials"
    (catalog / "demo").mkdir(parents=True)
    materials.mkdir()
    stock = b"item,boxes,units_per_box\npencil,6,4\n"
    (materials / "stock.csv").write_bytes(stock)
    case = {"materials": {"stock.csv": hfr.fingerprint(stock)}, "prompts": []}
    prompts = [("brief.txt", "库存共有多少支铅笔？"), ("02.txt", "取走三支后还剩多少支？")]
    for name, prompt in prompts:
        data = prompt.encode()
        (catalog / "demo" / name).write_bytes(data)
        case["prompts"].append({"file": name, **hfr.fingerprint(data)})
    manifest = {"version": 1, "cases": {"demo": case}}
    (catalog / "manifest.json").write_bytes(hfr.encode(manifest))
    return catalog, materials
