"""check_angles_morts.py — aucun magasin client d'Odoo hors des deux listes (REGLES §24).

Part d'ODOO (toutes les commandes des 24 derniers mois) et non des listes, avec un
filtre volontairement plus LARGE que gms_match : il attrape donc aussi les enseignes
mal orthographiees et les magasins sortis de la fenetre de 12 mois.
  1. magasin dans aucune liste (ni merch, ni televente, ni arret / NO-MERCH) ;
  2. magasin en televente sans aucun contact reel (commande, appel, note, visite)
     depuis plus de 90 jours — check_couverture_gms.py ne regarde que le merch.

A lancer apres les deux build_*_pool.py. Lecture seule. Code retour 1 si alerte.
Usage : python scripts/check_angles_morts.py [--data-dir DIR]
"""
import argparse
import csv
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_planning_pool import (DB, PASSWORD, connect, has_arret_tag,  # noqa: E402
                                 has_no_merch_tag, parse_visit_dates_from_comment)
from gms_match import PAS_GMS_PIDS, canon, is_gms, norm  # noqa: E402

LARGE_RE = re.compile(r"car+ef|del+ha[iy]?z|inter?ma|\bitm\b|\bspar\b|proxy\b|market\b|hyper\b|supermarch|"
                      r"louis del|\bcora\b|\bmatch\b|colruyt|leclerc\b|auchan")
PAS_MAGASIN_RE = re.compile(r"marketing")
SEUIL_TELE = 90
# Notes libres de Vanessa dans le fil Odoo (pas encore converties en tags [APPEL ...]).
NOTE_APPEL_RE = re.compile(r"refus|injoi|retel|commande|responsable|mail envoy|pas besoin|stock", re.I)
APPEL_RE = re.compile(r"\[APPEL (\d{4}-\d{2}-\d{2})", re.I)
# Absences voulues : pid -> motif. Toute entree doit etre une DECISION, jamais un oubli.
EXCLUSIONS = {
    6596: "Carrefour Belgium, centrale de facturation",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=str(Path(__file__).resolve().parent.parent / "data"))
    d = Path(ap.parse_args().data_dir)
    today = date.today()
    merch_f, tele_f = (sorted(d.glob(g))[-1] for g in ("planning_pool_*.csv", "televente_pool_*.csv"))
    lire = lambda f: {int(r["pid"]): r for r in csv.DictReader(f.open(encoding="utf-8"))}
    merch, tele = lire(merch_f), lire(tele_f)
    uid, m = connect()
    kw = lambda *a: m.execute_kw(DB, uid, PASSWORD, *a)

    sos = kw("sale.order", "search_read",
             [[("state", "in", ["sale", "done"]),
               ("date_order", ">=", (today - timedelta(days=730)).isoformat())]],
             {"fields": ["partner_id", "partner_shipping_id", "date_order", "amount_untaxed"]})
    mag = {}
    for s in sos:
        bill = canon(s["partner_id"][0])
        ship = canon((s["partner_shipping_id"] or s["partner_id"])[0])
        r = mag.setdefault(ship, {"bills": set(), "last": "", "ca": 0.0})
        r["bills"].add(bill)
        r["last"] = max(r["last"], s["date_order"][:10])
        r["ca"] += s["amount_untaxed"]
    ids = list(set(mag) | {b for r in mag.values() for b in r["bills"]} | set(tele))
    P = {}
    for i in range(0, len(ids), 500):
        for p in kw("res.partner", "read", [ids[i:i + 500]],
                    {"fields": ["name", "parent_id", "zip", "city", "comment", "sale_warn"]}):
            P[p["id"]] = p

    oublis = []
    for pid, r in mag.items():
        p = P[pid]
        fiches = {pid} | r["bills"]
        if fiches & (set(merch) | set(tele)) or fiches & PAS_GMS_PIDS or pid in EXCLUSIONS:
            continue
        parent = p["parent_id"][1] if p["parent_id"] else ""
        noms = " | ".join(dict.fromkeys(str(x) for x in [p["name"] or "", parent]
                                        + [P[b]["name"] for b in r["bills"]] if x))
        if PAS_MAGASIN_RE.search(norm(noms)):
            continue
        if not (is_gms(p["name"], parent, pid) or LARGE_RE.search(norm(noms))):
            continue
        if any(has_arret_tag(P[f]["comment"], P[f]["sale_warn"]) or has_no_merch_tag(P[f]["comment"])
               for f in fiches):
            continue
        oublis.append((r["last"], pid, noms[:60], p["city"] or "", round(r["ca"])))

    print(f"[*] listes : {merch_f.name} ({len(merch)}), {tele_f.name} ({len(tele)})")
    print(f"\n[{'!' if oublis else 'OK'}] {len(oublis)} magasin(s) client(s) dans AUCUNE liste")
    for last, pid, nom, city, ca in sorted(oublis, reverse=True):
        print(f"    #{pid:<7} derniere cmd {last}  {ca:>6} EUR/24 mois  {nom} ({city})")

    notes = {}
    for x in kw("mail.message", "search_read",
                [[("model", "=", "res.partner"), ("res_id", "in", list(tele)),
                  ("message_type", "=", "comment"),
                  ("date", ">=", (today - timedelta(days=SEUIL_TELE)).isoformat())]],
                {"fields": ["date", "res_id", "body"]}):
        b = re.sub(r"<[^>]+>", " ", str(x["body"] or "")).strip()
        if len(b) < 250 and NOTE_APPEL_RE.search(b):  # les relances de factures sont longues
            notes[x["res_id"]] = max(notes.get(x["res_id"], ""), x["date"][:10])

    muets = []
    for pid, r in tele.items():
        txt = re.sub(r"<[^>]+>", " ", str(P[pid]["comment"] or ""))
        contacts = [r["last_order"]] + APPEL_RE.findall(txt) + [
            x.isoformat() for x in parse_visit_dates_from_comment(txt)] + [notes.get(pid, "")]
        j = (today - date.fromisoformat(max(contacts))).days
        if j > SEUIL_TELE:
            muets.append((j, pid, r["magasin"], max(contacts)))
    print(f"\n[{'!' if muets else 'OK'}] {len(muets)} magasin(s) televente sans contact note depuis > {SEUIL_TELE} j")
    for j, pid, nom, c in sorted(muets, reverse=True):
        print(f"    #{pid:<7} {j:>4} j  (dernier contact {c})  {nom[:55]}")
    sys.exit(1 if oublis or muets else 0)


if __name__ == "__main__":
    main()
