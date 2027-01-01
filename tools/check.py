#!/usr/bin/env python3
"""Run before every push: python3 tools/check.py
Fails (exit 1) if the same thing could end up with two separate ticks."""
import json, math, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(s):
    D = json.JSONDecoder()
    data, e = D.raw_decode(s, s.index('const DATA=') + 11)
    tabs, e = D.raw_decode(s, s.index('TABS=', e) + 5)
    mig, e = D.raw_decode(s, s.index('MIG=', e) + 4)
    return data, tabs, mig

data, tabs, mig = load(open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read())
err, warn, first, where = [], [], {}, {}
tabids = {t['id'] for t in tabs}
for s in data:
    if s['tab'] not in tabids: err.append(f"unknown tab {s['tab']} in section {s['t']}")
    seen = set()
    for b in s['b']:
        if b['k'] != 'i': continue
        i = b.get('id', '')
        if not re.fullmatch(r'[0-9a-f]{10}', i): err.append(f"bad id {i!r}: {b['x'][:60]}")
        if i in seen: err.append(f"listed twice in one section ({s['t']}): {b['x'][:60]}")
        seen.add(i); where.setdefault(i, []).append(f"{s['tab']} / {s['t']}")
        if i in first and first[i] != b:
            err.append(f"same code, different text or pin ({i}): {b['x'][:60]}  [{' | '.join(where[i])}]")
        first.setdefault(i, b)

norm = lambda t: re.sub(r'[^a-z0-9]+', ' ', t.lower()).strip()
def title(t):
    t = re.sub(r'^\d+ · ', '', t)
    return norm(re.sub(r'\([^)]*\)', '', re.split(r' — |: | → ', t)[0]))
full, heads = {}, {}
for i, b in first.items():
    n = norm(b['x'])
    if n in full: err.append(f"same text, two codes ({full[n]}, {i}): {b['x'][:60]}")
    full[n] = i; heads.setdefault(title(b['x']), []).append(i)

def live_head():
    try: return load(subprocess.check_output(['git', '-C', ROOT, 'show', 'origin/main:index.html'], stderr=subprocess.DEVNULL).decode())[0]
    except Exception: return []
old = {b['id'] for s in live_head() for b in s['b'] if b['k'] == 'i'}
moved = {o for v in mig.values() for o in v}
for i in old - set(first) - moved: err.append(f"id {i} disappeared: its ticks would be lost. Add it to MIG under the id that replaces it")
for k, v in mig.items():
    if k not in first: err.append(f"MIG points at missing id {k}")
    for o in v:
        if o in first: err.append(f"MIG folds away id {o}, but it is still in use")

# new items that look like something already listed: reuse the existing block instead
for i in set(first) - old if old else []:
    b = first[i]; words = set(norm(b['x']).split())
    for j, c in first.items():
        if j == i: continue
        near = b.get('p') and c.get('p') and math.dist(b['p'], c['p']) < 12
        w2 = set(norm(c['x']).split()); share = len(words & w2) / max(1, min(len(words), len(w2)))
        if title(b['x']) == title(c['x']) or (near and share > .45) or share > .75:
            warn.append(f"NEW {i}: {b['x'][:80]}\n      may be {j}: {c['x'][:80]}")
for w in warn: print('CHECK', w)
for e_ in err: print('ERROR', e_)
print(f"{len(first)} things, {sum(len(v) for v in where.values())} places, {len(err)} errors, {len(warn)} possible duplicates")
sys.exit(1 if err else 0)
