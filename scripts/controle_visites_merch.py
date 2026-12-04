"""Controle quotidien : visites prevues au planning merchandiser sans trace terrain.

Demande de Nicolas (04/12/2026) : « envoie-moi par mail une alerte quand une
visite devait etre faite sur le planning merchandiser et qu'il n'y a aucun
message sur Slack, que ce soit pas possible de visiter ou autre chose concernant
le magasin. Je soupconne qu'on oublie parfois de mettre des photos et BDC. »

Pour chaque stop GMS du planning publie (planning_data.WEEKS) d'un jour PASSE :
  - AUCUNE TRACE   : aucun message #merchandiser ce jour-la sur ce magasin, pas
                     de tag [VISITE jour] sur la fiche Odoo, pas de commande ;
  - SANS PHOTO     : un message existe mais aucune photo (et il n'explique pas
                     que la visite etait impossible) ;
  - SANS COMMANDE  : visite avec photos, mais aucune commande Odoo du magasin
                     entre J-2 et J+3, et le message ne dit pas qu'il n'y avait
                     rien a remplir -> BDC oublie ou pas encode.
Les livraisons (k = 'livr') ne sont controlees que sur la trace.

Le mail part via mail.mail Odoo vers l'adresse de l'utilisateur Odoo du script
(Nicolas), JAMAIS vers un client. Il ne part que s'il y a de nouvelles
anomalies : chaque anomalie n'est signalee qu'une fois (etat local, hors repo).

Usage :
    python scripts/controle_visites_merch.py                 # dry-run, 4 derniers jours
    python scripts/controle_visites_merch.py --mail          # envoie le mail
    python scripts/controle_visites_merch.py --depuis 2026-11-30 --mail
"""
import argparse, json, os, re, sys, xmlrpc.client
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from slack_photos_vers_odoo import (token_depuis_claude, messages_depuis, resoudre,
                                    est_recap, norm, ODOO_URL, ODOO_DB, ODOO_USER, ODOO_PWD)
from televente_urgences import detecter_absence
import planning_data

TZ = timezone(timedelta(hours=1))   # Belgique (heure d'hiver ; l'ete +2 ne decale que la nuit)
ETAT = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Teatower" / "controle_visites_etat.json"
EMAIL_TO = os.environ.get("ALERTE_VISITES_EMAIL", ODOO_USER)
# Ni merch ni televente : livres en stop fixe (centrale Intermarche, cf. REGLES §15).
PIDS_IGNORES = {124363, 124364, 2927, 6598}

RX_IMPOSSIBLE = re.compile(
    r"pas (pu|fait|eu le temps|possible|pass|acc)|ferm|report|annul|absent|"
    r"pas de (responsable|gerant|chef)|refus|reviens|repasse|demain|travaux|inventaire|"
    r"\bstop\b|en attente|attend|analys")
RX_RIEN_A_REMPLIR = re.compile(
    r"pas (de )?besoin|rien (a|de) (remplir|mettre|commander)|complet|plein|stock ok|"
    r"pas de (commande|bdc|bon)|rien command|pas command|juste (une )?visite|visite seule|ok rien")


def jours_planning():
    """{date: [stop, ...]} pour toutes les semaines publiees."""
    out = {}
    today = date.today()
    for w in planning_data.WEEKS:
        for d in w.get("days", []):
            m = re.search(r"(\d{2})/(\d{2})", d.get("h", ""))
            if not m:
                continue
            jj, mm = int(m.group(1)), int(m.group(2))
            jour = min((date(y, mm, jj) for y in (today.year - 1, today.year, today.year + 1)),
                       key=lambda x: abs((x - today).days))
            out.setdefault(jour, []).extend(d.get("stops", []))
    return out


def stops_controles(stops):
    for s in stops:
        k = s.get("k")
        if k not in ("visite", "impl", "livr"):
            continue
        m = re.search(r"\(#(\d+)\)\s*$", s.get("n", ""))
        if not m:
            continue                      # boutique Teatower, depot... : pas un magasin client
        pid = int(m.group(1))
        if pid in PIDS_IGNORES or s["n"].lower().startswith("boutique teatower"):
            continue
        nom = re.sub(r"\s*\(#\d+\)\s*$", "", s["n"])
        yield pid, nom, k, s.get("t", "")


def passages_slack(token, depuis):
    """Messages #merchandiser regroupes en passages (photos orphelines rattachees)."""
    oldest = datetime.combine(depuis, datetime.min.time(), TZ).timestamp()
    msgs = sorted(messages_depuis(token, oldest), key=lambda m: float(m["ts"]))
    passages = []
    for m in msgs:
        texte = re.sub(r"<@[^>]+>", "", m.get("text") or "").strip()
        imgs = [f for f in m.get("files") or [] if str(f.get("mimetype", "")).startswith("image/")]
        if not texte and imgs and passages:
            p = passages[-1]
            if p["user"] == m.get("user") and float(m["ts"]) - p["ts_last"] < 1200:
                p["imgs"] += len(imgs)
                p["ts_last"] = float(m["ts"])
                continue
        if not texte and not imgs:
            continue
        if texte and est_recap(texte):
            continue
        passages.append({"user": m.get("user"), "texte": texte, "imgs": len(imgs),
                         "ts_last": float(m["ts"]),
                         "jour": datetime.fromtimestamp(float(m["ts"]), TZ).date()})
    return passages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--depuis", help="premier jour controle AAAA-MM-JJ (defaut : J-4)")
    ap.add_argument("--mail", action="store_true", help="envoyer le mail d'alerte")
    ap.add_argument("--tout", action="store_true", help="ignorer l'etat (re-signaler)")
    args = ap.parse_args()

    today = date.today()
    depuis = date.fromisoformat(args.depuis) if args.depuis else today - timedelta(days=4)
    plan = {j: s for j, s in jours_planning().items() if depuis <= j < today}
    if not plan:
        print("[*] aucun jour de planning a controler")
        return

    token = os.environ.get("SLACK_TOKEN") or token_depuis_claude()
    if not token:
        sys.exit("[X] pas de token Slack")
    passages = passages_slack(token, depuis)

    uid = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/common").authenticate(
        ODOO_DB, ODOO_USER, ODOO_PWD, {})
    models = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/object", allow_none=True)

    def call(mo, me, a, k=None):
        return models.execute_kw(ODOO_DB, uid, ODOO_PWD, mo, me, a, k or {})

    anomalies = []
    for jour in sorted(plan):
        stops = list(stops_controles(plan[jour]))
        if not stops:
            continue
        candidats = [(pid, nom) for pid, nom, _, _ in stops]
        # passages du jour (et du lendemain avant 10:00 : message poste le soir tard / le matin)
        du_jour = [p for p in passages if p["jour"] == jour or
                   (p["jour"] == jour + timedelta(days=1) and
                    datetime.fromtimestamp(p["ts_last"], TZ).hour < 10)]
        par_pid = {}
        for p in du_jour:
            for ligne in [p["texte"].split("\n")[0], p["texte"]]:
                r = resoudre(ligne, candidats) if ligne else None
                if r:
                    par_pid.setdefault(r[0], []).append(p)
                    break
        pids = [pid for pid, _, _, _ in stops]
        fiches = {f["id"]: f for f in call("res.partner", "read", [pids], {"fields": ["comment"]})}
        for pid, nom, k, heure in stops:
            ps = par_pid.get(pid, [])
            txt = norm(" ".join(p["texte"] for p in ps))
            photos = sum(p["imgs"] for p in ps)
            cm = re.sub(r"<[^>]+>", " ", fiches.get(pid, {}).get("comment") or "")
            tag = f"[VISITE {jour:%Y-%m-%d}" in cm
            so = call("sale.order", "search_read",
                      [[("partner_id", "child_of", pid), ("state", "!=", "cancel"),
                        ("date_order", ">=", f"{jour - timedelta(days=2)} 00:00:00"),
                        ("date_order", "<=", f"{jour + timedelta(days=3)} 23:59:59")]],
                      {"fields": ["name"], "limit": 1})
            explique = bool(RX_IMPOSSIBLE.search(txt) or detecter_absence(" ".join(p["texte"] for p in ps)))
            if not ps and not tag:
                if so and k == "livr":
                    continue
                anomalies.append((jour, pid, nom, k, heure, "AUCUNE TRACE",
                                  "aucun message #merchandiser sur ce magasin"
                                  + (f" (commande {so[0]['name']} existe)" if so else " ni commande Odoo")))
                continue
            if k == "livr" or explique:
                continue
            if ps and photos == 0:
                anomalies.append((jour, pid, nom, k, heure, "SANS PHOTO",
                                  "message sans photo : « %s »" % ps[0]["texte"][:90].replace("\n", " ")))
            elif not so and not RX_RIEN_A_REMPLIR.search(txt):
                quoi = (f"{photos} photo(s)" if ps else "visite notée dans Odoo")
                anomalies.append((jour, pid, nom, k, heure, "SANS COMMANDE",
                                  f"{quoi}, mais aucune commande Odoo J-2/J+3 "
                                  "(BDC oublié ou pas encodé ?)"))

    etat = {} if args.tout or not ETAT.exists() else json.loads(ETAT.read_text(encoding="utf-8"))
    nouvelles = [a for a in anomalies if f"{a[0]}|{a[1]}|{a[5]}" not in etat]
    print(f"[*] {len(plan)} jour(s) controle(s) depuis {depuis} | {len(anomalies)} anomalie(s), "
          f"{len(nouvelles)} nouvelle(s)")
    for a in anomalies:
        flag = "+" if a in nouvelles else "="
        print(f"  {flag} {a[0]:%a %d/%m} {a[4][:5]:5} {a[5]:14} #{a[1]:<7} {a[2][:45]:45} {a[6]}")

    if not nouvelles or not args.mail:
        return
    lignes = "".join(
        f"<tr><td>{a[0]:%d/%m}</td><td>{a[4][:5]}</td><td><b>{a[5]}</b></td>"
        f"<td>{a[2]} (#{a[1]})</td><td>{a[6]}</td></tr>" for a in nouvelles)
    body = (f"<p>Visites prévues au planning merchandiser sans trace complète sur Slack "
            f"#merchandiser / Odoo ({len(nouvelles)} nouvelle(s)).</p>"
            "<table border='1' cellpadding='4' cellspacing='0' style='border-collapse:collapse'>"
            "<tr><th>Jour</th><th>Heure</th><th>Alerte</th><th>Magasin</th><th>Détail</th></tr>"
            f"{lignes}</table><p>AUCUNE TRACE = ni message, ni tag [VISITE], ni commande. "
            "SANS PHOTO = message sans photo. SANS COMMANDE = photos mais pas de commande "
            "Odoo et le message ne dit pas « rien à remplir ».</p>")
    mail_id = call("mail.mail", "create", [[{
        "subject": f"Teatower — {len(nouvelles)} visite(s) merch sans trace ({today:%d/%m})",
        "body_html": body, "email_to": EMAIL_TO, "email_from": EMAIL_TO,
        "auto_delete": True}]])
    try:
        call("mail.mail", "send", [mail_id])
    except xmlrpc.client.Fault as e:
        # send() renvoie None : Odoo ne sait pas le serialiser, mais le mail est parti.
        if "marshal None" not in str(e):
            raise
    for a in nouvelles:
        etat[f"{a[0]}|{a[1]}|{a[5]}"] = today.isoformat()
    ETAT.parent.mkdir(parents=True, exist_ok=True)
    ETAT.write_text(json.dumps(etat, indent=1), encoding="utf-8")
    print(f"[+] mail envoye a {EMAIL_TO} ({len(nouvelles)} anomalie(s))")


if __name__ == "__main__":
    main()
