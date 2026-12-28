#!/usr/bin/env python3
"""F-511 spike harness. spike.py build <b|b2|c> | freeze | run <tag> <trial> | score <tag> <trial> [--detail]
Prints counts only for the held-out runs b and c, and won't dispatch on them before the freeze."""
import collections, hashlib, json, math, os, random, re, subprocess, sys
H = os.path.expanduser("~"); R502 = H + "/.tachi/runs/502"; S = H + "/.tachi/runs/511/spike"; WT = H + "/.tachi/wt/511"
sys.path.insert(0, WT + "/scripts")
import tachi_parts as tp, tachi_parsers as tpar
SAMPLE = WT + "/examples/agentic-app/sample-report/threats.md"
BASE = {"b": SAMPLE, "b2": SAMPLE, "c": R502 + "/c-gen2/docs/security/2026-12-27T11-37-11/threats.md"}
HELD = ("b", "c"); AGENT = S + "/repeat-linker.md"; CONTRACT = WT + "/specs/511-link-repeated-findings/contracts/links.md"
PROMPT = "Read and follow the links input at %s. Reply only as your instructions say."
TABLES = [s for s in tp.THREATS_MD_SECTIONS if s.keyed == "prefixes"]
CAT = {p: s.key for s in TABLES for p in s.prefixes}; ORDER = [s.key for s in TABLES]
cat = lambda i: CAT[i.split("-")[0]]; num = lambda i: int(i.split("-")[1])
idkey = lambda i: (ORDER.index(cat(i)), i.split("-")[0], num(i))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
def load(p): return json.load(open(p))
def dump(o, p): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(json.dumps(o, indent=1, ensure_ascii=False))

def carried(tag):
    """This run's open carried rows: the parsers', and the split tables' rows that they leave out (RK-7)."""
    raw = open(BASE[tag], "rb").read(); txt = raw.decode(); rows = tp.baseline_rows(tpar, raw); out = {}
    for s in TABLES:
        for k, r in rows[s.key].items(): out[k] = (r["component"], r["threat"])
    n = len(out); head = None; sect = None
    for line in txt.split("\n"):
        if line.startswith("#"): sect = line; head = None
        if not line.startswith("|") or not re.match(r"#+ .*?(3\.\d|4\.[12])", sect or ""): head = head if line.startswith("|") else None; continue
        c = [x.strip() for x in re.split(r"(?<!\\)\|", line)[1:-1]]
        if c[0] == "ID": head = c; continue
        if head and re.fullmatch(r"[A-Z]+-\d+", c[0]):
            k = tp.canonical_finding_id(c[0])
            if k not in out and len(c) == len(head): out[k] = (c[head.index("Component")], c[head.index("Threat")].replace("**", ""))
    openids = {tp.canonical_finding_id(f["id"]) for f in tpar.parse_reference_set(txt)["open"]}
    return {k: v for k, v in out.items() if k in openids}, n, len(openids)

def items(tag):
    """Judged NEW findings with fresh IDs in dispatch order, and their labels. B2's merged ones are out."""
    its = load(f"{R502}/{tag}-items.json"); base, parsed, nopen = carried(tag); nxt = {}
    for k in base: p = k.split("-")[0]; nxt[p] = max(nxt.get(p, 0), num(k))
    kept = [i for i in its if i["kind"] == "kept"]; kv = {v["item"]: v for v in load(f"{R502}/{tag}-kept-verdicts.json")}; kq = load(f"{R502}/{tag}-kept.json")
    filed = [i for i in its if i["kind"] in "=~"]; random.Random(502).shuffle(filed)
    pv = {v["pair"]: v for v in load(f"{R502}/{tag}-pairs-verdicts.json")}; pq = load(f"{R502}/{tag}-pairs.json"); pk = load(f"{R502}/{tag}-pairs-key.json")
    lab = {}
    for n, i in enumerate(kept, 1):
        assert kq[n-1]["text"] == i["threat"]; v = kv[n]; lab[id(i)] = ("kept", v["verdict"], v["candidate"])
    for n, i in enumerate(filed, 1):
        assert pq[n-1]["text_b"] == i["threat"] and pk[str(n)] == i["target"]; lab[id(i)] = ("filed", pv[n]["verdict"], i["target"])
    out = []
    for i in its:
        if id(i) not in lab: continue
        p = i["local"].split("-")[0]; nxt[p] = nxt.get(p, 0) + 1
        k = lab[id(i)]; out.append(dict(id=f"{p}-{nxt[p]}", component=i["component"], threat=i["threat"], set=k[0], verdict=k[1], named=tp.canonical_finding_id(k[2]) if k[2] else None))
    return out, base, parsed, nopen

def build(tag):
    its, base, parsed, nopen = items(tag); g = collections.defaultdict(lambda: ([], []))
    for i in its: g[(i["component"].casefold(), cat(i["id"]))][0].append(i)
    for k, (c, t) in base.items():
        key = (c.casefold(), cat(k))
        if key in g: g[key][1].append((k, t))
    groups = []
    for (c, ct), (new, old) in g.items():
        if not old: continue
        new.sort(key=lambda i: idkey(i["id"])); old.sort(key=lambda o: idkey(o[0]))
        groups.append(dict(component=new[0]["component"], category=ct, new=[dict(id=i["id"], threat=i["threat"]) for i in new], carried=[dict(id=k, threat=t) for k, t in old]))
    groups.sort(key=lambda x: (ORDER.index(x["category"]), idkey(x["new"][0]["id"])))
    batches = [[]]; n = ch = 0
    for x in groups:
        a = len(x["new"]); b = sum(len(f["threat"]) for f in x["new"] + x["carried"])
        if batches[-1] and (n + a > 40 or ch + b > 60000): batches.append([]); n = ch = 0
        batches[-1].append(x); n += a; ch += b
    d = f"{S}/{tag}/inputs"
    for f in (os.listdir(d) if os.path.isdir(d) else []): os.remove(d + "/" + f)
    for j, b in enumerate(batches, 1): dump(dict(schema="tachi.links-input/1", batch=f"links-{j:03d}", groups=b), f"{d}/links-{j:03d}.json")
    inp = {f["id"] for x in groups for f in x["new"]}; tgt = {f["id"]: k for k, x in enumerate(groups) for f in x["carried"]}; src = {f["id"]: k for k, x in enumerate(groups) for f in x["new"]}
    dump([dict(i, in_group=i["id"] in inp, named_reachable=bool(i["named"]) and i["id"] in src and tgt.get(i["named"]) == src[i["id"]]) for i in its], f"{S}/labels/{tag}.json")
    L = load(f"{S}/labels/{tag}.json"); vc = collections.Counter((i["set"], i["verdict"]) for i in L)
    print(tag, "judged", len(L), dict(vc), "| groups", len(groups), "batches", [sum(len(x["new"]) for x in b) for b in batches], "| NEW with a group", len(inp), "| carried", len(base), f"(parsers {parsed}, open {nopen})",
          "| SAME/PARTIAL whose named target isn't in the group:", collections.Counter(i["verdict"] for i in L if i["verdict"] in ("SAME", "PARTIAL") and not i["named_reachable"]))

def frozen(): return dict(agent=sha(AGENT), prompt=hashlib.sha256(PROMPT.encode()).hexdigest(), contract=hashlib.sha256(open(CONTRACT, "rb").read()[:2587]).hexdigest())  # sections 1 to 3; at the freeze, the whole file
def freeze():
    p = S + "/FROZEN.json"; assert not os.path.exists(p), "already frozen: there is no second freeze"
    dump(frozen(), p); import shutil; shutil.copy(AGENT, S + "/repeat-linker.frozen.md"); print(frozen())

def run(tag, trial):
    if tag in HELD: assert os.path.exists(S + "/FROZEN.json") and load(S + "/FROZEN.json") == frozen(), "held-out run: not frozen, or the text differs from the frozen one"
    d = f"{S}/{tag}/{trial}"; assert not os.path.exists(d), "trial exists"
    p = d + "/proj"; os.makedirs(p + "/.claude/agents/tachi"); os.makedirs(p + "/links/inputs")
    open(p + "/.claude/agents/tachi/repeat-linker.md", "w").write(open(AGENT).read())
    names = sorted(os.listdir(f"{S}/{tag}/inputs"))
    for f in names: open(f"{p}/links/inputs/{f}", "w").write(open(f"{S}/{tag}/inputs/{f}").read())
    subprocess.run("git init -q && git add -A && git -c user.name=x -c user.email=x@x commit -qm i", shell=True, cwd=p, check=True)
    want = {f[:-5]: PROMPT % f"{p}/links/inputs/{f}" for f in names}
    msg = ("Make exactly these %d Agent calls, all in one message, each with subagent_type \"tachi-repeat-linker\" and the description and prompt given, copied character for character. Do nothing else, read no file. When all of them have returned, reply DONE.\n\n" % len(want)
           + "\n".join(f"description: {k}\nprompt: {v}\n" for k, v in want.items()))
    env = dict(HOME=H, USER=os.environ["USER"], LOGNAME=os.environ["USER"], SHELL="/bin/bash", TERM="xterm-256color", LANG="en_US.UTF-8", CLAUDE_CODE_EFFORT_LEVEL="medium", CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS="0",
               PATH=f"{H}/.local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin")
    r = subprocess.run(["claude", "-p", "--setting-sources", "project", "--effort", "medium", "--permission-mode", "auto", "--output-format", "json", msg], cwd=p, env=env, capture_output=True, text=True, timeout=1800)
    open(d + "/session.json", "w").write(r.stdout); open(d + "/session.err", "w").write(r.stderr); ses = json.loads(r.stdout)
    sd = f"{H}/.claude/projects/{re.sub(r'[^A-Za-z0-9]', '-', p)}/{ses['session_id']}/subagents"; got = {}; meta = {}
    for f in sorted(os.listdir(sd)):
        if not f.endswith(".jsonl"): continue
        rows = [json.loads(l) for l in open(f"{sd}/{f}")]; first = rows[0]["message"]["content"]; first = first if isinstance(first, str) else first[0].get("text", "")
        k = next((k for k, v in want.items() if v == first.strip()), None); text = ""; models = set(); tools = collections.Counter(); out = 0
        for m in rows:
            if m["type"] != "assistant": continue
            models.add(m["message"].get("model")); out += m["message"].get("usage", {}).get("output_tokens", 0)
            for c in m["message"]["content"]:
                if c["type"] == "text" and c["text"].strip(): text = c["text"]
                if c["type"] == "tool_use":
                    tools[c["name"]] += 1
                    if c["name"] == "SubagentHandback": text = c["input"].get("message", "")
        if k: got[k] = text; meta[k] = dict(models=sorted(x for x in models if x), tools=dict(tools), output_tokens=out, version=rows[0].get("version"))
        else: meta["UNMATCHED " + f] = first[:200]
    for k, t in got.items(): dump(dict(text=t), f"{d}/replies/{k}.json")
    dump(dict(batches=meta, missing=sorted(set(want) - set(got)), cost=ses.get("total_cost_usd"), ms=ses.get("duration_ms"), frozen=frozen()), d + "/meta.json"); print("cost", ses.get("total_cost_usd"), "ms", ses.get("duration_ms"), "missing", sorted(set(want) - set(got)), meta)

def links(tag, trial):
    """FR-3's rules on each reply. Returns {new id: target or None}, dropped by rule, unchecked."""
    res, dropped, unchecked = {}, collections.Counter(), []
    for f in sorted(os.listdir(f"{S}/{tag}/inputs")):
        k = f[:-5]; inp = load(f"{S}/{tag}/inputs/{f}"); grp = {x["id"]: g for g in inp["groups"] for x in g["new"]}; rp = f"{S}/{tag}/{trial}/replies/{f}"
        try:
            text = load(rp)["text"]; b = re.findall(r"```[a-z]*\n(.*?)\n\s*```", text, re.S)[-1]; o = json.loads(b); assert set(o) == {"schema", "batch", "findings"} and o["schema"] == "tachi.links-return/1" and o["batch"] == k
            if text.strip().split("\n")[-1].strip() != f"DONE {k}": dropped["no DONE line (kept)"] += 1
        except Exception as e: print("  batch", k, "invalid:", type(e).__name__); unchecked += list(grp); continue
        for r in o["findings"]:
            n, t = r.get("new"), r.get("may_repeat")
            if set(r) != {"new", "may_repeat"}: dropped["keys"] += 1; continue
            if n not in grp: dropped["source"] += 1; continue
            if n in res: dropped["second"] += 1; continue
            if t is not None and t not in {x["id"] for x in grp[n]["carried"]}: dropped["target"] += 1; res[n] = None; continue
            res[n] = t
        unchecked += [n for n in grp if n not in res]
    return res, dropped, unchecked

def wilson(k, n, z=1.96):
    if not n: return "n/a"
    p = k/n; d = 1+z*z/n; c = (p+z*z/2/n)/d; h = z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d
    return f"{k}/{n} = {100*p:.1f}% [{100*(c-h):.1f}, {100*(c+h):.1f}]"

def classify(tag, trial):
    """right / wrong / unjudged (or judged blind) for every link; blind verdicts come from spike/blind-verdicts.json, keyed tag|new|target."""
    L = {i["id"]: i for i in load(f"{S}/labels/{tag}.json")}; res, dropped, un = links(tag, trial); bp = S + "/blind-verdicts.json"; blind = load(bp) if os.path.exists(bp) else {}; rows = []
    for n, i in L.items():
        t = res.get(n); how = None
        if t:
            if i["set"] == "kept" and i["verdict"] == "NEW": how = "wrong"
            elif t == i["named"]: how = {"SAME": "right", "PARTIAL": "right-partial", "DIFFERENT": "wrong"}[i["verdict"]]
            else: how = {"SAME": "right", "PARTIAL": "right-partial", "DIFFERENT": "wrong"}.get(blind.get(f"{tag}|{n}|{t}"), "unjudged")
        rows.append(dict(i, link=t, how=how, unchecked=n in un))
    return rows, dropped, un

def score(tags, trial, detail=False):
    rows = []; dropped = collections.Counter(); un = 0
    for t in tags.split("+"): r, d, u = classify(t, trial); rows += [dict(x, tag=t) for x in r]; dropped += d; un += len(u)
    lk = [r for r in rows if r["link"]]; c = collections.Counter(r["how"] for r in lk); right = c["right"]+c["right-partial"]; wrong = c["wrong"]
    same = [r for r in rows if r["verdict"] == "SAME"]; miss = [r for r in same if r["how"] not in ("right", "right-partial")]
    part = [r for r in rows if r["verdict"] == "PARTIAL"]; plinked = sum(r["how"] in ("right", "right-partial") for r in part)
    non = [r for r in rows if r["verdict"] in ("NEW", "DIFFERENT")]; nw = [r for r in non if r["how"] == "wrong"]
    print(f"== {tags} {trial}: links {len(lk)} {dict(c)} | unchecked {un} | dropped {dict(dropped)}")
    print("  SC-1 wrong links (judged):", wilson(wrong, right+wrong), "| unjudged", c["unjudged"], "| if every PARTIAL link is wrong:", wilson(wrong+c["right-partial"], right+wrong))
    print("  SC-2 missed repeats:", wilson(len(miss), len(same)), "| of them linked to an unjudged target", sum(r["how"] == "unjudged" for r in miss), "| if an unlinked PARTIAL is a miss:", wilson(len(miss)+len(part)-plinked, len(same)+len(part)))
    print("  SC-3 wrong links on non-repeats:", wilson(len(nw), len(non)), "| unjudged there", sum(r["how"] == "unjudged" for r in non))
    if detail:
        assert not set(tags.split("+")) & set(HELD), "no detail on held-out runs"
        inp = {f["id"]: f["threat"] for t in tags.split("+") for b in os.listdir(f"{S}/{t}/inputs") for g in load(f"{S}/{t}/inputs/{b}")["groups"] for f in g["new"]+g["carried"]}
        for r in rows:
            if r["how"] == "wrong" or r in miss: print(f"\n[{'WRONG' if r['how']=='wrong' else 'MISSED'}] {r['id']} ({r['set']}, reader {r['verdict']} {r['named']}) linked {r['link']} ({r['how']})\n NEW: {r['threat']}\n NAMED: {inp.get(r['named'])}\n LINKED: {inp.get(r['link'])}")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "build": build(a[1])
    elif a[0] == "freeze": freeze()
    elif a[0] == "run": run(a[1], a[2])
    elif a[0] == "score": score(a[1], a[2], "--detail" in a)
