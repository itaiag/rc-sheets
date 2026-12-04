"""Check a Gazetteer data module before building: «label|key» links and duplicate anchor ids.

    python .claude/skills/gazetteer/check_data.py gaz_glantri

Walks the module's SECTIONS objects (not the source text, so links split across concatenated strings are seen
whole). For m:/smu:/scl:/sdr: keys it prints OK or MISSING and the Hebrew RC name, so the label can be compared
with the RC's wording. Plain keys are listed: each must be in the page's ProseLinks in reference.py.
"""
import importlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "data"), str(ROOT)]
sys.stdout.reconfigure(encoding="utf-8")
G = importlib.import_module(sys.argv[1])
import monsters, spells  # noqa: E402

MONS = {m[0]: m[1] for m in monsters.M}


def flat(d):
    return {s["en"]: s["he"] for lvl in d.values() for s in lvl}


TABLES = {"m": MONS, "smu": flat(spells.MU), "scl": flat(spells.CLERIC), "sdr": flat(spells.DRUID)}


def walk(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, (list, tuple)):
        for x in o:
            yield from walk(x)


seen, plain, missing = set(), set(), 0
for s in walk(G.SECTIONS):
    for label, key in re.findall(r"«([^|»]+)\|([^»]+)»", s):
        if (label, key) in seen:
            continue
        seen.add((label, key))
        kind, _, name = key.partition(":")
        if name and kind in TABLES:
            ok = name in TABLES[kind]
            missing += not ok
            print(("OK      " if ok else "MISSING ") + f"{key} [{label}] RC: {TABLES[kind].get(name)}")
        else:
            plain.add(key)
print("plain keys (must be in the ProseLinks):", sorted(plain))
ids = [sid for sid, _, _ in G.SECTIONS] + [b[1] for s in G.SECTIONS for b in s[2]
                                          if isinstance(b, tuple) and b and b[0] == "h3"]
dup = sorted({i for i in ids if ids.count(i) > 1})
print(len(ids), "ids; duplicates:", dup or "none", "; missing links:", missing)
