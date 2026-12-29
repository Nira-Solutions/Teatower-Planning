"""_opt_s01_boutiques.py — S01 2027 avec les 4 boutiques Teatower (Nicolas 29/12/2026).
Flux de S48 : Namur mardi (1er), Rocourt + Liège jeudi (1er/2e), Waterloo vendredi (2e, après la centrale).
Sortie : planning/_s01_boutiques.json."""
import csv, json, math, random, time, urllib.request
from datetime import date, timedelta
import _forecast_s01_s02 as C
F = C.F
GEOF = F.ROOT / "data" / "geo_gms_cache.json"; MATF = F.ROOT / "data" / "osrm_matrix_cache.json"
ADR = {"TT_NAMUR": ("Rue du Pont 3, 5000 Namur", 50.46345, 4.86790),
       "TT_LIEGE": ("Rue Saint-Paul 7, 4000 Liège", 50.64090, 5.57130),
       "TT_ROCOURT": ("Chaussée de Tongres 269, 4000 Rocourt", 50.67420, 5.54560)}
geo = json.loads(GEOF.read_text(encoding="utf-8"))
new = [k for k in ADR if k not in F.IDX]
if new:
    for k in new: geo[k] = [ADR[k][1], ADR[k][2], "fixed"]
    keys, dur = F.KEYS, F.DUR
    def tab(src, dst):
        pts = src + [x for x in dst if x not in src]
        u = "http://router.project-osrm.org/table/v1/driving/" + ";".join(f"{geo[p][1]},{geo[p][0]}" for p in pts)
        u += "?sources=" + ";".join(str(pts.index(x)) for x in src) + "&destinations=" + ";".join(str(pts.index(x)) for x in dst) + "&annotations=duration"
        time.sleep(1)
        return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "route-planner/1.0"}), timeout=60).read())["durations"]
    for k in new:
        go, back = [], []
        for i in range(0, len(keys), 80):
            ch = keys[i:i + 80]; go += tab([k], ch)[0]; back += [r[0] for r in tab(ch, [k])]
        for i, r in enumerate(dur): r.append(back[i])
        dur.append(go + [0.0]); keys.append(k); F.IDX[k] = len(keys) - 1; F.MAT["addrs"][k] = ADR[k][0]
    GEOF.write_text(json.dumps(geo, indent=1, ensure_ascii=False), encoding="utf-8")
    MATF.write_text(json.dumps(F.MAT), encoding="utf-8")
F.BOUTIQUES_TT = {"TT_WATERLOO", *ADR}
for k in F.BOUTIQUES_TT: F.CONSTR[k] = dict(days={1, 2, 3, 4}, earliest=F.M("10:00"))
PRE = {0: [], 1: ["TT_NAMUR"], 2: [], 3: ["TT_ROCOURT", "TT_LIEGE"], 4: ["TT_WATERLOO"]}
F.load_s47()
C._sem["mon"] = mon = date(2027, 1, 4); fri = mon + timedelta(4); lim = F.M("17:00")
tv = {r["pid"] for r in csv.DictReader(open(F.TV, encoding="utf-8"))}
pool = {r["pid"]: r for r in csv.DictReader(open(F.POOL, encoding="utf-8"))
        if r["statut"] == "Actif" and r["pid"] not in F.EXCLUDE and r["pid"] not in tv and r["pid"] in F.IDX}
last = {p: max(date.fromisoformat(r["last_visit"]), F.S47.get(p, date.min)) for p, r in pool.items()}
cyc = {p: int(r["cycle_days"]) for p, r in pool.items()}; cyc["3153"] = 21
due = {p: last[p] + timedelta(cyc[p]) for p in pool}
base = {"121874","2909","5878","119818","8159","6597","130902","50967","6838","3153","2952","123297","123346","5449","128635","116686","5755","122991","5441","5750","119819","123302","115879","119815","120499","8169"}
top = lambda p: pool[p]["classe"] in ("TOP", "HIGH")
def sch(i, r):
    return F.schedule([(k, 20) for k in PRE[i]] + [(p, 25) for p in r], i, lim, fixed_first=("CENTRALE", 45) if i == 4 else None)
memo = {}
def cost(i, r):
    if (i, r) not in memo:
        s = sch(i, r)
        # marge : retour visé <= 16:30
        memo[i, r] = None if s is None else s[1] + 6 * max(0, s[1] - 990)
    return memo[i, r]
# à la date d'échéance : TOP/HIGH jamais reportés (§19)
miss = lambda p: 5000 if top(p) else 900 + 20 * max(0, (fri - due[p]).days)
# ordre retenu à la main après la recherche : Sombreffe le matin, Assesse le mardi (journée légère)
FIXE = [("5755","121874","2909","8169","119815","120499","5878"), ("6597","122991","5750"),
        ("115879","123297","123346","5449","128635","3153","116686","5441"),
        ("119818","123302","119819"), ("50967","6838","130902","2952")]
best = (0, FIXE, set()) if FIXE else None
for seed in range(4):
    random.seed(seed); S = [()] * 5; out = set(base)
    cur = sum(cost(i, r) for i, r in enumerate(S)) + sum(map(miss, out)); t0 = time.time(); T = 0 if FIXE else 12
    while (e := time.time() - t0) < T:
        temp = 300 * (1 - e / T) ** 2 + 1; N = list(S); o = set(out); m = random.random()
        if m < .4 and o:
            p = random.choice(sorted(o)); i = random.randrange(5); r = list(N[i]); r.insert(random.randint(0, len(r)), p); o.discard(p)
            if random.random() < .4 and len(r) > 1:
                q = random.choice([x for x in r if x != p]); r.remove(q); o.add(q)
            N[i] = tuple(r)
        else:
            i = random.randrange(5)
            if not N[i]: continue
            r = list(N[i]); p = r.pop(random.randrange(len(r))); N[i] = tuple(r); j = random.randrange(5)
            r = list(N[j]); r.insert(random.randint(0, len(r)), p); N[j] = tuple(r)
        cs = [cost(i, r) for i, r in enumerate(N)]
        if None in cs: continue
        c = sum(cs) + sum(map(miss, o))
        if c <= cur or random.random() < math.exp((cur - c) / temp):
            S, out, cur = N, o, c
            if best is None or c < best[0]: best = (c, list(S), set(o))
    print("seed", seed, best[0], sorted(best[2]))
_, S, out = best
wk = []
for i, r in enumerate(S):
    s = sch(i, r); d = mon + timedelta(i)
    wk.append(dict(date=d.isoformat(), centrale=i == 4, stops=s[0], ret=s[1], lunch=s[2]))
    print(d, "retour", F.hm(s[1]), "pause", F.hm(s[2][0]))
    for k, a, b in s[0]:
        p = pool.get(k); print("  ", F.hm(a), F.hm(b), k, *((p["classe"], (p["display_name"] or p["store_name"])[:40], "vu", last[k], "du", due[k]) if p else ()))
print("REPORTES", [(p, pool[p]["classe"], pool[p]["store_name"], str(due[p])) for p in out])
(F.ROOT / "planning" / "_s01_boutiques.json").write_text(json.dumps(dict(id="s01", monday="2027-01-04", limit=lim, days=wk, missed=[], forced={}, prev={p: last[p].isoformat() for p in base}), indent=1), encoding="utf-8")
