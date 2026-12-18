#!/usr/bin/env python3
"""spec_diff — net change of a ticket's AC / EC / business rules over a time window.

Read-only. Input: one issue JSON saved from the tracker (with its change history and comments).
It compares the description as it was BEFORE the first edit inside the window with the latest
description, so many small edits that cancel out report nothing.

Usage: spec_diff.py scan --file <issue.json> --since <ISO time> [--section "<heading>=<NAME>" ...]
Text model: wiki / markdown-ish description. Table rows start with an id like AC_01 / EC_01.
"""
import argparse, hashlib, json, re, sys, unicodedata
from datetime import datetime

WANTED = {  # heading prefix (lowercase) -> section name; extend with --section
    "business rules": "BR",
    "acceptance criteria": "AC",
    "exceptional case": "EC",
    "exception": "EC",
    "precondition": "PRE",
}
HEAD = re.compile(r"^\*{1,2}([^*]+?):?\*{1,2}:?\s*(.*)$")
ROWID = re.compile(r"^(AC|EC)_\d+$")
ZW = dict.fromkeys(map(ord, "\u200b\u200c\u200d\ufeff"), None)


def norm(s):
    s = unicodedata.normalize("NFKC", s).translate(ZW).replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()


def split_cells(line):
    line = line.strip()
    if not line.endswith("|"):
        return []
    return [norm(c.replace("\\|", "|")) for c in re.split(r"(?<!\\)\|", line)[1:-1]]


def extract(text, wanted=None):
    """-> {"items": {"AC_01": text}, "blocks": {"BR": [lines], ...}}"""
    wanted = wanted or WANTED
    items, blocks, cur = {}, {}, None
    for raw in text.splitlines():
        line = raw.rstrip()
        m = HEAD.match(line.strip())
        if m:
            name = norm(m.group(1)).lower()
            cur = next((v for k, v in wanted.items() if name.startswith(k)), None)
            rest = norm(m.group(2))
            if cur not in (None, "AC", "EC") and rest:
                blocks.setdefault(cur, []).append(rest)
            continue
        if cur is None or not line.strip():
            continue
        if cur in ("AC", "EC"):
            cells = split_cells(line)
            if len(cells) >= 2 and ROWID.match(cells[0]):
                items[cells[0]] = " | ".join(cells[1:])
        else:
            t = norm(line) if line.lstrip().startswith("|") else norm(line.replace("*", " "))
            if t:
                blocks.setdefault(cur, []).append(t)
    return {"items": items, "blocks": blocks}


def _h(s):
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def diff(old, new):
    ch = []
    for k in sorted(set(old["items"]) | set(new["items"])):
        a, b = old["items"].get(k), new["items"].get(k)
        if a is None:
            ch.append({"id": k, "kind": "added", "new": b})
        elif b is None:
            ch.append({"id": k, "kind": "removed", "old": a})
        elif _h(a) != _h(b):
            ch.append({"id": k, "kind": "modified", "old": a, "new": b})
    for sec in sorted(set(old["blocks"]) | set(new["blocks"])):
        a, b = old["blocks"].get(sec, []), new["blocks"].get(sec, [])
        if a != b:
            ch.append({"id": sec, "kind": "block_changed",
                       "removed_lines": [x for x in a if x not in b],
                       "added_lines": [x for x in b if x not in a]})
    return ch


def _t(x):
    return datetime.fromisoformat(re.sub(r"([+-]\d\d)(\d\d)$", r"\1:\2", x))


def scan_issue(issue, since, wanted=None):
    """issue = tracker JSON with changelog.histories and fields.comment.comments."""
    cut = _t(since)
    edits = []
    for hist in issue.get("changelog", {}).get("histories", []):
        if _t(hist["created"]) <= cut:
            continue
        for it in hist.get("items", []):
            if it.get("field") == "description":
                edits.append((hist["created"], hist["author"], it.get("fromString") or "", it.get("toString") or ""))
    edits.sort(key=lambda e: _t(e[0]))
    out = {"description_edits": len(edits), "editors": [], "changes": []}
    if edits:
        out["editors"] = sorted({(e[1].get("displayName"), e[1].get("accountId")) for e in edits})
        out["last_edit"] = edits[-1][0]
        out["changes"] = diff(extract(edits[0][2], wanted), extract(edits[-1][3], wanted))
    out["comments"] = [
        {"created": c["created"], "author": c["author"].get("displayName"), "accountId": c["author"].get("accountId")}
        for c in issue.get("fields", {}).get("comment", {}).get("comments", []) if _t(c["created"]) > cut]
    return out


def main(argv=None):
    p = argparse.ArgumentParser(prog="spec_diff")
    p.add_argument("cmd", choices=["scan"])
    p.add_argument("--file", required=True)
    p.add_argument("--since", required=True)
    p.add_argument("--section", action="append", default=[], metavar="HEADING=NAME",
                   help="extra heading to track as a block, e.g. 'out of scope=OUT'")
    a = p.parse_args(argv)
    wanted = dict(WANTED)
    for s in a.section:
        k, _, v = s.partition("=")
        if not (k and v):
            sys.exit("--section needs HEADING=NAME")
        wanted[norm(k).lower()] = v.strip().upper()
    with open(a.file) as f:
        print(json.dumps(scan_issue(json.load(f), a.since, wanted), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
