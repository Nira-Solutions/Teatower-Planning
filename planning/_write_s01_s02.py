"""_write_s01_s02.py — écrit S1 et S2 (2027) dans planning_data.py depuis _forecast_weeks.json,
avec le rendu de _forecast_write.py (Nicolas 28/12/2026)."""
import csv, re
from datetime import date
from pprint import pformat
import _forecast_write as W

W.POOL = {r["pid"]: r for r in csv.DictReader(open(W.ROOT / "data" / "planning_pool_2026-12-28.csv", encoding="utf-8"))}
W.marvin = lambda d: None  # fin des livraisons de Marvin le 23/12
EXTRA = {  # (badges, note)
    ("s1", "3153"): (["Toutes les 3 semaines"], "Faire contrôler par un responsable AVANT de remplir."),
    ("s1", "121874"): (["Toutes les 2 semaines", "LE MATIN"], ""),
    ("s1", "6838"): (["À NE PLUS REPORTER"], "Retiré du jeu 24/12. Demander Mme Galletas."),
    ("s1", "128635"): (["Lun / mer 11h-14h"], ""),
    ("s1", "123297"): (["LE MATIN"], "Responsable absent le 04/12 : demander à le voir."),
    ("s1", "2952"): (["21 JOURS MAX"], ""),
    ("s1", "2909"): (["Lundi uniquement"], ""),
    ("s1", "6597"): (["Hyper — MATIN"], ""),
    ("s2", "6999"): (["Hyper — MATIN"], "Voir David : il veut discuter d’un rayon d’un mètre de facing."),
    ("s2", "9046"): (["Hyper — MATIN"], ""),
    ("s2", "113746"): (["Hyper — MATIN"], ""),
    ("s2", "3000"): (["Mardi matin"], "Contact merch : Vanessa / Audry."),
    ("s2", "114681"): (["14 JOURS MAX"], ""),
    ("s2", "122091"): (["Toutes les 2 semaines"], ""),
    ("s2", "8779"): (["Le jeudi"], ""),
}
META = {"s1": ("S01 · 04/01-08/01", "Semaine du 4 au 8 janvier 2027 (S01)",
               "Vendredi 08/01 : centrale Intermarché à Gosselies avant 10:00. Aucune boutique Teatower dans les tournées."),
        "s2": ("S02 · 11/01-15/01 (prévisionnel)", "Semaine du 11 au 15 janvier 2027 (S02) — prévisionnel",
               "Prévisionnel : à ajuster en fin de S01 avec les commandes et les visites réelles. Vendredi 15/01 : centrale Intermarché avant 10:00.")}
out = []
for w in W.W["weeks"]:
    wid = {"s01": "s1", "s02": "s2"}[w["id"]]
    wk = W.build_week(w)
    for d, src in zip(wk["days"], w["days"]):
        for s, (k, _, _) in zip(d["stops"], src["stops"]):
            if k == "CENTRALE":
                if wid == "s1":
                    s["so"] = "S07081 + commande de la semaine"
                    s["note"] = "1ᵉʳ stop, départ 08:30 PILE. S07081 n’a pas pu être livrée le 24/12. Colis chargés la veille."
                continue
            od = [b for b in s["b"] if "OVERDUE" in b]
            bad, note = EXTRA.get((wid, k), ([], ""))
            s["b"] = [W.POOL[k]["classe"]] + od + bad
            if s.get("rg"): s["rg"] = s["rg"].replace(" — visite placée mercredi", "")
            if note: s["note"] = (note + " " + s.get("note", "")).strip()
    nav, title, note = META[wid]
    wk.update(id=wid, nav=nav, title=title, note=note, bt_txt={}, active=False)
    out.append(f"{wid.upper()} = {pformat(wk, width=140, sort_dicts=False)}\n")

p = W.ROOT / "scripts" / "planning_data.py"
s = p.read_text(encoding="utf-8")
s = re.sub(r"\n# ---- 2027 S1-S2.*?(?=\nWEEKS = \[)", "", s, flags=re.S)
head, tail = s.rsplit("\nWEEKS = [", 1)
# --- S53 : d'ici Wépion ajouté le mer 30/12 après Bouge
if "(#3248)" not in head.split("\nS53 = ")[1]:
    a = "'note': 'Passage tous les 14 jours exigé par le magasin (17/12).'}],\n"
    assert head.count(a) == 1
    head = head.replace(a, a.replace("}],\n", "},\n") + """                     {'t': '15:04 - 15:34',
                      'k': 'visite',
                      'b': ['PRIORITAIRE', 'REPRISE MARCHANDISE'],
                      'ls': '04/12 (26j)',
                      'lsc': 'mid',
                      'n': 'd’ici Wépion (#3248)',
                      'a': 'Chaussée de Dinant 1232, 5100 Wépion',
                      'c': 'Anthony — +32 81 39 53 82 — epicerie.wepion@d-ici.be',
                      'note': 'REPRENDRE DE LA MARCHANDISE, À VALIDER AVEC LE MAGASIN : la même commande a été livrée 2 fois (S06895 et S06937), en reprendre une. Au maximum : 6 I0839, 6 I0832, 12 C0197, 12 V0711, 12 V0917, 18 V0918, 12 C0196, 12 V0891 (90 pièces, garder de la place dans la camionnette). Compter avec le responsable, noter les quantités reprises sur le bon et le faire signer (note de crédit à faire).'}],
""")
    i = head.index("\nS53 = "); h, x = head[:i], head[i:]
    for old, new in [("'sub': '6 stops (6 visites) — 4 magasins repris du mer 23/12 (tournée annulée)'", "'sub': '7 stops (6 visites + 1 reprise) — reprise de marchandise chez d’ici Wépion'"),
                     ("Libramont-Chevigny → Bouge'", "Libramont-Chevigny → Bouge → Wépion'"),
                     ("'km': '274'", "'km': '%s'" % W.km_route(["2864", "125094", "5442", "117407", "122091", "114681", "3248"])),
                     ("'ret': '15:28'", "'ret': '16:17'"),
                     ("'Chaussée de Louvain 336, 5004 Bouge']", "'Chaussée de Louvain 336, 5004 Bouge',\n                     'Chaussée de Dinant 1232, 5100 Wépion']"),
                     ("'nav': 'S53 · 28/12-01/01 (en préparation)'", "'nav': 'S53 · 28/12-01/01'"),
                     ("(S53) — en préparation'", "(S53)'")]:
        assert x.count(old) == 1, old
        x = x.replace(old, new)
    head = h + x
s = head.rstrip() + "\n\n# ---- 2027 S1-S2 (planning/_write_s01_s02.py, Nicolas 28/12/2026)\n" + "\n".join(out) + "\nWEEKS = [S47, S48, S49, S50, S51, S52, S53, S1, S2]\n"
p.write_text(s, encoding="utf-8")
print("[+] S53 modifiée, S1 et S2 écrites")
