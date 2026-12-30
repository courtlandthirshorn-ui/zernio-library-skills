#!/usr/bin/env python3
"""vidIQ slots: 00:47, 03:47, 05:47 UTC, max 3 posts per rolling 24h.
Prints 'SLOT <iso> in Nm' if a slot is within 60 min and allowed, else 'WAIT next slot <iso>'."""
import csv, datetime as dt, os
SLOTS = [(0, 47), (3, 47), (5, 47)]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
now = dt.datetime.now(dt.timezone.utc)
posted = []
p = os.path.join(ROOT, "clip-state", "posted.csv")
if os.path.exists(p):
    for row in csv.reader(open(p)):
        if row:
            posted.append(dt.datetime.fromisoformat(row[0].replace("Z", "+00:00")))
recent = [t for t in posted if now - t < dt.timedelta(hours=24)]
cands = sorted(dt.datetime.combine(now.date() + dt.timedelta(days=d), dt.time(h, m), dt.timezone.utc)
               for d in (0, 1) for h, m in SLOTS)
nxt = next(c for c in cands if c > now - dt.timedelta(minutes=15))
done = any(abs((t - nxt).total_seconds()) < 1800 for t in posted)
mins = (nxt - now).total_seconds() / 60
if len(recent) < 3 and not done and mins <= 60:
    print(f"SLOT {nxt.isoformat()} in {mins:.0f}m (posted 24h: {len(recent)})")
else:
    print(f"WAIT next slot {nxt.isoformat()} (posted 24h: {len(recent)}{', slot done' if done else ''})")
