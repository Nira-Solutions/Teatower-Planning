"""
_opt_s01_s02.py — répartition équilibrée des tournées S01 / S02 2027 par recherche
locale (contraintes et horaires de _forecast_s01_s02.py). Sortie : _forecast_weeks.json.
"""
import csv, json, math, random, time
from datetime import date, timedelta
import _forecast_s01_s02 as C
F = C.F
MAX14 = {"114681", "122091", "121874"}  # délai demandé / exigé par le magasin
# S01 : ordre retenu à la main à partir de la recherche (Hyper Wépion à 15 j, journées complètes)
FIXE = {"s01": [("121874", "2909", "5878", "119818", "8159"),
                ("6597", "130902", "50967", "6838", "3153", "2952"),
                ("123297", "123346", "5449", "128635", "116686", "5755"),
                ("122991", "5441", "5750", "119819", "123302"),
                ("115879", "119815", "120499", "8169")],
        # S02 : magasins isolés (Spa, Lierneux, Tubize, Linthout) ajoutés dans les journées courtes (REGLES §14)
        "s02": [("122091", "123303", "113746", "8558"),
                ("6999", "9046", "3000", "114681"),
                ("116869", "5653", "128388", "7649", "126498"),
                ("8779", "124368", "114704"),
                ("114763", "124182", "5484", "123997", "120035", "113216")]}
random.seed(7)
F.load_s47()
tv = {r["pid"] for r in csv.DictReader(open(F.TV, encoding="utf-8"))}
pool = {r["pid"]: r for r in csv.DictReader(open(F.POOL, encoding="utf-8"))
        if r["statut"] == "Actif" and r["pid"] not in F.EXCLUDE and r["pid"] not in tv and r["pid"] in F.IDX}
last = {p: max(date.fromisoformat(r["last_visit"]), F.S47.get(p, date.min)) for p, r in pool.items()}
cyc = {p: int(r["cycle_days"]) for p, r in pool.items()}
cyc["3153"] = 21  # Nivelles : passage toutes les 3 semaines demandé (04/12)
res, prev = [], {}
for wid, mon, lim in list.__iter__(F.WEEKS):
    C._sem["mon"] = mon
    fri = mon + timedelta(4); days = [mon + timedelta(i) for i in range(5)]
    due = {p: last[p] + timedelta(cyc[p]) for p in pool}
    ok = lambda p: any(F.window(p, i) for i in range(5))
    must = {p for p in pool if due[p] <= fri + timedelta(2) and ok(p)}
    fill = {p for p in pool if p not in must and ok(p) and due[p] <= fri + timedelta(12) and (fri - last[p]).days >= 21}
    top = lambda p: pool[p]["classe"] in ("TOP", "HIGH")
    memo = {}
    def daycost(i, r):
        k = (i, r)
        if k in memo: return memo[k]
        s = F.schedule([(p, 25) for p in r], i, lim, fixed_first=("CENTRALE", 45) if i == 4 else None)
        if s is None: c = None
        else:
            n = len(r) + (i == 4)
            c = s[1] - 510 - 25 * n + 2 * max(0, s[1] - 975) + 45 * max(0, 5 - n) ** 1.5 + 60 * max(0, n - 7)
            for p in r:
                g = (days[i] - due[p]).days
                if g > 0: c += g * (3000 if p in MAX14 else 25 if top(p) else 5)
                elif g < -3: c += (-g - 3) * (8 if p in must else 12 if wid == 's01' else 3)  # S01 : ne pas vider S02
        memo[k] = c
        return c
    miss = lambda p: (4000 if top(p) else 1500) if p in must else 110
    S = [tuple() for _ in days]; out = set(must | fill)
    cur = sum(daycost(i, r) for i, r in enumerate(S)) + sum(map(miss, out)); best = (cur, list(S), set(out))
    t0 = time.time(); T = 0 if wid in FIXE else 20
    while T and (e := time.time() - t0) < T:
        temp = 250 * (1 - e / T) ** 2 + 1
        N = list(S); o = set(out); m = random.random()
        if m < .45 and o:
            p = random.choice(tuple(o)); i = random.randrange(5); r = list(N[i]); r.insert(random.randint(0, len(r)), p); o.discard(p); N[i] = tuple(r)
            if random.random() < .4 and len(r) > 1:
                q = random.choice([x for x in r if x != p]); r.remove(q); o.add(q); N[i] = tuple(r)
        else:
            i = random.randrange(5)
            if not N[i]: continue
            r = list(N[i]); p = r.pop(random.randrange(len(r))); N[i] = tuple(r)
            if m < .9:
                j = random.randrange(5); r = list(N[j]); r.insert(random.randint(0, len(r)), p); N[j] = tuple(r)
            else: o.add(p)
        cs = [daycost(i, r) for i, r in enumerate(N)]
        if None in cs: continue
        c = sum(cs) + sum(map(miss, o))
        if c <= cur or random.random() < math.exp((cur - c) / temp):
            S, out, cur = N, o, c
            if c < best[0]: best = (c, list(S), set(o))
    _, S, out = best
    if wid in FIXE: S = FIXE[wid]; out = (must | fill) - {p for r in S for p in r}
    wk = []
    for i, r in enumerate(S):
        s = F.schedule([(p, 25) for p in r], i, lim, fixed_first=("CENTRALE", 45) if i == 4 else None)
        for p in r: prev.setdefault(wid, {})[p] = last[p].isoformat()
        wk.append(dict(date=days[i].isoformat(), centrale=i == 4, stops=s[0], ret=s[1], lunch=s[2]))
        print(wid, days[i], "retour", F.hm(s[1]))
        for k, a, b in s[0]:
            p = pool.get(k)
            print("   ", F.hm(a), k, *( (p["classe"], (p["display_name"] or p["store_name"])[:42], "vu", last[k], "du", due[k], f"{(days[i]-last[k]).days}j") if p else ("",)))
    for i, r in enumerate(S):
        for p in r: last[p] = days[i]
    print("  NON CASES :", [(p, pool[p]["store_name"][:30], str(due[p])) for p in out if p in must], "| du mais interdit :",
          [(p, pool[p]["store_name"][:30]) for p in pool if due[p] <= fri and not ok(p)])
    res.append(dict(id=wid, monday=mon.isoformat(), limit=lim, days=wk, missed=[], forced={}))
(F.ROOT / "planning" / "_forecast_weeks.json").write_text(json.dumps(dict(weeks=res, prev_visit=prev), ensure_ascii=False, indent=1), encoding="utf-8")
