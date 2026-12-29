"""_write_s01_boutiques.py — remplace S1 dans planning_data.py : 4 boutiques Teatower dans
les tournées (Nicolas 29/12/2026). Garde les fiches magasins de S1, recalcule jours et heures."""
import json, re
from datetime import date, timedelta
from pprint import pformat
import _forecast_write as W
import planning_data as P
J = json.loads((W.ROOT / "planning" / "_s01_boutiques.json").read_text(encoding="utf-8"))
old = {}
for d in P.S1["days"]:
    for s in d["stops"]:
        if s["n"].startswith("Boutique"): continue
        old[re.search(r"#(\d+)\)", s["n"]).group(1) if "Centrale" not in s["n"] else "CENTRALE"] = s
W.POOL = {r["pid"]: r for r in __import__("csv").DictReader(open(W.ROOT / "data" / "planning_pool_2026-12-28.csv", encoding="utf-8"))}
RGN = "boutique ouverte à partir de 10:00"
TT = {"TT_NAMUR": dict(n="Boutique Teatower Namur (#97042)", a="Rue du Pont 3, 5000 Namur", c="équipe boutique Namur — +32 81 66 30 07",
                       rg=RGN + " | piétonnier : accès libre 9h-11h30, hors créneau déchargement seul (ne jamais stationner)"),
      "TT_ROCOURT": dict(n="Boutique Teatower Rocourt", a="Chaussée de Tongres 269-271, 4000 Rocourt (Shopping Cora Rocourt)", c="équipe boutique Rocourt", rg="jamais avant 10:00"),
      "TT_LIEGE": dict(n="Boutique Teatower Liège", a="Rue Saint-Paul 7, 4000 Liège", c="équipe boutique Liège — 04 343 54 72", rg=RGN),
      "TT_WATERLOO": W.FIXED["TT_WATERLOO"]}
CITY = {"TT_NAMUR": "Namur", "TT_ROCOURT": "Rocourt", "TT_LIEGE": "Liège"}
def W_TT(k):
    m = json.loads((W.ROOT / "data" / "osrm_matrix_cache.json").read_text(encoding="utf-8")); x = {a: i for i, a in enumerate(m["keys"])}
    return round(m["dur"][x["BASE"]][x[k]] / 60 * 1.15)


days, seen = [], []
for d in J["days"]:
    dt = date.fromisoformat(d["date"]); stops, cities = [], []; nb = {"v": 0, "b": 0}
    for i, (k, a, b) in enumerate(d["stops"]):
        t = f"{W.hm(a)} - {W.hm(b)}"; seen.append(k)
        if k in TT:
            nb["b"] += 1; pv = dt - timedelta(1)
            note = f"DÉPÔT — colis préparé le {W.JOURS[pv.weekday()].lower()} {W.ddmm(pv)}."
            if i == 0:
                note += f" 1ᵉʳ stop : départ de Baillonville vers {W.hm((a - W_TT(k)) // 5 * 5)} suffit (ouverture 10:00)."
            s = dict(t=t, k="livr", b=["Dépôt marchandise", "Demande Nicolas"], ls="dépôt marchandise", lsc="fresh", **TT[k], note=note)
        else:
            s = dict(old[k], t=t)
            if k != "CENTRALE":
                nb["v"] += 1
                lv = date.fromisoformat(J["prev"][k]); gap = (dt - lv).days
                cyc = 21 if k == "3153" else int(W.POOL[k]["cycle_days"]) if k in W.POOL else 28
                s["b"] = [x for x in s["b"] if "OVERDUE" not in x]
                if gap > cyc: s["b"].insert(1, f"{gap - cyc}j OVERDUE")
                s["ls"] = f"{W.ddmm(lv)} ({gap}j)"; s["lsc"] = "fresh" if gap < 21 else "mid" if gap < 60 else "stale"
            n = re.sub(r"\s*Pause déjeuner 30 min juste après \([^)]*\)\.", "", s.get("note", "")).strip()
            if b == d["lunch"][0]:
                n = f"{n} Pause déjeuner 30 min juste après ({W.hm(b)}-{W.hm(b + 30)}).".strip()
            s.pop("note", None)
            if n: s["note"] = n
        stops.append(s)
        c = CITY.get(k) or W.city(k)
        if c not in cities: cities.append(c)
    ks = [k for k, _, _ in d["stops"]]
    parts = (["1 livraison centrale"] if d["centrale"] else []) + ([f"{nb['b']} dépôt{'s' * (nb['b'] > 1)} boutique"] if nb["b"] else []) + [f"{nb['v']} visites"]
    days.append({"h": f"{W.JOURS[dt.weekday()]} {W.ddmm(dt)}", "sub": f"{len(stops)} stops ({', '.join(parts)})", "zone": " → ".join(cities),
                 "km": W.km_route(ks), "ret": W.hm(d["ret"]), "lim": "17:00", "stops": stops, "addrs": [s["a"] for s in stops]})
# Delhaize de Marche #8159 : visité le lun 28/12 (S07104), plus dû en S01
assert set(old) - {"8159"} <= set(seen) and len(seen) == len(set(seen))
S1 = dict(P.S1, days=days, note="Boutiques Teatower : Namur mardi (1ᵉʳ stop), Rocourt + Liège jeudi (1ᵉʳ et 2ᵉ stops), Waterloo vendredi (2ᵉ stop, après la centrale). "
          "Vendredi 08/01 : centrale Intermarché à Gosselies avant 10:00.")
p = W.ROOT / "scripts" / "planning_data.py"; s = p.read_text(encoding="utf-8")
i = s.index("\nS1 = {"); j = s.index("\nS2 = {")
p.write_text(s[:i] + f"\nS1 = {pformat(S1, width=140, sort_dicts=False)}\n" + s[j:], encoding="utf-8")
for d in days:
    print(d["h"], d["sub"], d["km"], "km", d["ret"])
    for x in d["stops"]: print("  ", x["t"], x["n"], x["b"], x.get("note", ""))
