#!/usr/bin/env python3
# Copyright 2026 Anthropic PBC
# SPDX-License-Identifier: Apache-2.0

"""libcompare.py BEFORE.tsv AFTER.tsv   (two tables of libtwins.py, over the same ROOT)

Prints what moved, twin by twin. Exit status 1 if a twin that BEFORE admits, or lets stand with its hole,
is missing or refused AFTER, or if a panic is new."""

import sys
from collections import Counter


def load(p):
    return {
        tuple(r[:6]): r
        for r in (l.rstrip("\n").split("\t") for l in open(p, encoding="utf8"))
    }


a, b = load(sys.argv[1]), load(sys.argv[2])
ks = [k for k in a if k in b]
at = lambda k: (k[1].split("/")[-1], k[2], k[4], k[5])
print("twins in both", len(ks), "| by project", Counter(k[0] for k in ks).most_common())
print(
    "admitted, or standing with the hole: before",
    sum(1 for row in a.values() if row[6] == "0"),
    "| after",
    sum(1 for row in b.values() if row[6] == "0"),
)
lost = [
    (k, b[k][7] if k in b else "missing")
    for k, row in a.items()
    if row[6] == "0" and (k not in b or b[k][6] != "0")
]
gained = [k for k in ks if a[k][6] != "0" and b[k][6] == "0"]
print(
    "LOST",
    len(lost),
    Counter((k[5], reason) for k, reason in lost).most_common(8),
    [at(k) + (reason,) for k, reason in lost[:20]],
)
print(
    "gained",
    len(gained),
    Counter((k[5], a[k][7]) for k in gained).most_common(8),
    [at(k) for k in gained][:10],
)
print(
    "kinds moved",
    Counter(
        (a[k][7], b[k][7])
        for k in ks
        if a[k][6] != "0" and b[k][6] != "0" and a[k][7] != b[k][7]
    ).most_common(8),
)
panics = [k for k, row in b.items() if row[8] and (k not in a or not a[k][8])]
print(
    "PANIC new",
    len(panics),
    [at(k) for k in panics][:8],
    "| before",
    sum(1 for row in a.values() if row[8]),
    "after",
    sum(1 for row in b.values() if row[8]),
)
sys.exit(1 if lost or panics else 0)
