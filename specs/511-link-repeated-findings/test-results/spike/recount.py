"""python3 recount.py: SC-1 to SC-3 from results.json (every judged finding, its label, and its link in each scoring run)."""
import json, math, os
R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")))
def w(k, n):
    p, z = k / n, 1.96; d = 1 + z*z/n; c = (p + z*z/2/n) / d; h = z * math.sqrt(p*(1-p)/n + z*z/4/n/n) / d
    return "%d/%d = %.1f%% [%.1f, %.1f]" % (k, n, 100*p, 100*max(0, c-h), 100*(c+h))
for name, runs in (("B1+C (held out)", ("B1", "C")), ("B1", ("B1",)), ("C", ("C",)), ("B2", ("B2",)), ("all three", ("B1", "B2", "C"))):
    rows = [r for x in runs for r in R[x]]; same = [r for r in rows if r["verdict"] == "SAME"]; part = [r for r in rows if r["verdict"] == "PARTIAL"]; non = [r for r in rows if r["verdict"] in ("NEW", "DIFFERENT")]
    for s in range(3):
        how = lambda r: (r["links"][s] or {}).get("scored"); ok = ("right", "right-partial"); lk = [r for r in rows if r["links"][s]]
        wrong = sum(how(r) == "wrong" for r in lk); par = sum(how(r) == "right-partial" for r in lk); miss = sum(how(r) not in ok for r in same)
        print("%-16s run %d | SC-1 %s | SC-2 %s | SC-3 %s || strict: SC-1 with PARTIAL wrong %s; SC-2 with an unlinked PARTIAL missed %s" % (
            name, s+1, w(wrong, len(lk)), w(miss, len(same)), w(sum(how(r) == "wrong" for r in non), len(non)), w(wrong+par, len(lk)), w(miss + sum(how(r) not in ok for r in part), len(same)+len(part))))
