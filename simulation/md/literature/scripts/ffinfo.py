#!/usr/bin/env python3
"""Summarize a ReaxFF ffield file: header line, element list, which bond / off-diagonal / angle
entries involve given elements. Treats the file as data only. Usage: python3 -I ffinfo.py FILE [El ...]"""
import sys

path = sys.argv[1]
focus = sys.argv[2:] or ["Fe", "C", "H"]
L = open(path, encoding="utf-8", errors="replace").read().splitlines()
print("header:", L[0].strip()[:300])
i = 1
ngen = int(L[i].split()[0]); i += 1 + ngen
nat = int(L[i].split()[0]); i += 4
els = []
for k in range(nat):
    els.append(L[i].split()[0]); i += 4
print("elements:", " ".join(els))
idx = {n + 1: e for n, e in enumerate(els)}
nb = int(L[i].split()[0]); i += 2
bonds = []
for k in range(nb):
    t = L[i].split(); bonds.append((idx[int(t[0])], idx[int(t[1])], t[2] if len(t) > 2 else '')); i += 2
no = int(L[i].split()[0]); i += 1
offd = []
for k in range(no):
    t = L[i].split(); offd.append((idx[int(t[0])], idx[int(t[1])])); i += 1
na = int(L[i].split()[0]); i += 1
ang = []
for k in range(na):
    t = L[i].split(); ang.append(tuple(idx.get(int(x), '?') for x in t[:3])); i += 1
fs = set(focus)
print("bonds with focus elements:", [f"{a}-{b} (De_sigma={d})" for a, b, d in bonds if {a, b} <= fs])
print("off-diagonal with focus elements:", [f"{a}-{b}" for a, b in offd if {a, b} <= fs])
print("angles with Fe and C:", sum(1 for t in ang if 'Fe' in t and 'C' in t), "| angles with Fe and H:", sum(1 for t in ang if 'Fe' in t and 'H' in t),
      "| examples:", [ "-".join(t) for t in ang if 'Fe' in t][:12])
