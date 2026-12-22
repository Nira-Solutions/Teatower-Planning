"""Check-list merchandiser : planning compare a Odoo, postee dans #b2b-teatower.

Demande de Nicolas (22/12/2026). Pour chaque magasin prevu au planning :
visite + photo, commande, facture + Peppol, note de credit + Peppol, retour stock.

    python scripts/checklist_merch_slack.py --soir               # a blanc : tournee du jour
    python scripts/checklist_merch_slack.py --soir --poster      # 18:00, dans Slack
    python scripts/checklist_merch_slack.py --matin --poster     # 08:15, points encore ouverts (7 j)
    python scripts/checklist_merch_slack.py --soir --jour 2026-12-21

LECTURE SEULE dans Odoo. Un seul message par jour et par mode (etat local).
Si Slack refuse (jeton expire), le texte part par mail a Nicolas, jamais a un client.
"""
import argparse, html, json, os, re, sys, urllib.request, xmlrpc.client
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from slack_photos_vers_odoo import (token_depuis_claude, resoudre, norm, ALIAS,
                                    ODOO_URL, ODOO_DB, ODOO_USER, ODOO_PWD)
from controle_visites_merch import (jours_planning, stops_controles, passages_slack,
                                    RX_IMPOSSIBLE, RX_RIEN_A_REMPLIR, EMAIL_TO, TZ)

# Tache planifiee : sortie redirigee en cp1252, les emojis feraient planter print().
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ETAT = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Teatower" / "checklist_merch_etat.json"
DEBUT = date(2026, 12, 21)          # pas de rappel sur l'historique d'avant la procedure
CANAL_PUBLICATION = "C087KL3U6PL"  # #b2b-teatower, visible de toute l equipe (Nicolas 22/12/2026)
TAGS = "👀 <@U0409L1SGP3> <@U01032Y31AL>"   # Jerome Carlier, Nicolas Raes (Nicolas 22/12/2026)
SIGNATURE = TAGS + "\n_Nira - agent_"
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


def nom_court(n):
    n = re.sub(r"^.*?Affilié \d+ - ", "", n)
    return re.sub(r"^.{3,30}? - (?=(Intermarché|Delhaize|Carrefour|Spar)\b)", "", n).strip()


def statut_piece(p):
    """(icone, texte, probleme) d'une facture ou d'une note de credit."""
    nom = p["name"] or "brouillon"
    if p["state"] != "posted":
        return "⏳", f"{nom} à valider", "à valider"
    if "carrefour belgium" in norm(p["commercial_partner_id"][1]):
        return "✅", f"{nom} (Carrefour : sans Peppol)", None
    e = p["peppol_move_state"]
    if e == "error":
        return "❌", f"{nom} : erreur Peppol", "erreur Peppol"
    if e == "done":
        return "✅", f"{nom} Peppol OK", None
    if p["peppol_is_sent"]:
        return "📤", f"{nom} envoyée par Peppol", None
    if p["is_move_sent"]:
        return "✅", f"{nom} envoyée par e-mail", None
    return "❌", f"{nom} pas envoyée", "pas envoyée"


def controler(call, jour, stops, passages, plan):
    """[(ligne Slack, [points ouverts], commande HT, avoir HT, visite)] d'une journee."""
    cands = [(pid, nom) for pid, nom, _, _ in stops]
    par = {}
    for p in passages:
        h = datetime.fromtimestamp(p["ts_last"], TZ)
        if p["jour"] != jour and not (p["jour"] == jour + timedelta(days=1) and h.hour < 8):
            continue
        l1 = p["texte"].split("\n")[0]
        pid = ALIAS.get(" ".join(norm(l1).split()))
        if pid not in dict(cands):
            r = resoudre(l1, cands) if l1 else None
            pid = r[0] if r else None
        if pid:
            par.setdefault(pid, []).append(p)
    a, z = f"{jour - timedelta(days=2)} 00:00:00", f"{jour + timedelta(days=3)} 23:59:59"
    champs = ["name", "state", "amount_untaxed", "peppol_move_state", "peppol_is_sent",
              "is_move_sent", "commercial_partner_id"]
    fiches = {f["id"]: f["comment"] or "" for f in
              call("res.partner", "read", [[p for p, _ in cands]], {"fields": ["comment"]})}
    out = []
    for pid, nom, k, _ in stops:
        nom, ps, ouverts, bouts = nom_court(nom), par.get(pid, []), [], []
        txt = norm(" ".join(p["texte"] for p in ps))
        photos = sum(p["imgs"] for p in ps)
        sos = call("sale.order", "search_read", [[("partner_shipping_id", "child_of", pid),
                   ("state", "!=", "cancel"), ("date_order", ">=", a), ("date_order", "<=", z)]],
                   {"fields": ["name", "state", "amount_untaxed", "invoice_ids", "delivery_status"]})
        ncs = call("account.move", "search_read", [[("partner_shipping_id", "child_of", pid),
                   ("move_type", "=", "out_refund"), ("state", "!=", "cancel"),
                   ("create_date", ">=", f"{jour} 00:00:00"), ("create_date", "<=", z)]], {"fields": champs})
        trace = bool(ps) or f"[VISITE {jour}" in fiches.get(pid, "")
        visite = trace or bool(sos)
        if not visite:
            out.append((f"❌ *{nom}* : aucune trace de la visite", [f"*{nom}* : aucune trace de la visite"], 0, 0, False))
            continue
        if not sos and not ncs and RX_IMPOSSIBLE.search(txt) and not RX_RIEN_A_REMPLIR.search(txt):
            suite = sorted(j for j, ss in plan.items() if j > jour and pid in [s[0] for s in stops_controles(ss)])
            if suite:
                out.append((f"🔁 *{nom}* : passage impossible, replacé le {suite[0]:%d/%m}", [], 0, 0, False))
            else:
                out.append((f"❌ *{nom}* : passage impossible, à replacer",
                            [f"*{nom}* : passage impossible, à replacer au planning"], 0, 0, False))
            continue
        if ps and not photos:
            bouts.append("❌ photo manquante"); ouverts.append("photo manquante")
        if not sos:
            if k == "livr" or RX_RIEN_A_REMPLIR.search(txt) or (not ps and trace):
                bouts.append("livraison faite" if k == "livr" else "pas de commande")
            else:
                bouts.append("❌ commande non encodée"); ouverts.append("commande non encodée")
        for s in sos:
            if s["state"] != "sale":
                bouts.append(f"⏳ commande {s['name']} à confirmer"); ouverts.append(f"commande {s['name']} à confirmer")
                continue
            bouts.append(f"commande {s['name']}")
            fs = [f for f in call("account.move", "read", [s["invoice_ids"]], {"fields": champs + ["move_type"]})
                  if f["state"] != "cancel" and f["move_type"] == "out_invoice"] if s["invoice_ids"] else []
            if not fs:
                bouts.append("❌ facture manquante"); ouverts.append(f"{s['name']} à facturer")
            for f in fs:
                i, t, pb = statut_piece(f)
                bouts.append(f"{i} facture {t}")
                if pb:
                    ouverts.append(f"facture {f['name'] or s['name']} {pb}")
        for n in ncs:
            i, t, pb = statut_piece(n)
            bouts.append(f"{i} note de crédit {t}")
            if pb:
                ouverts.append(f"note de crédit {n['name'] or ''} {pb}".replace("  ", " "))
        if ncs or "reprise" in txt:
            if not ncs:
                bouts.append("❌ note de crédit manquante"); ouverts.append("reprise sans note de crédit")
            ins = call("stock.picking", "search_read", [[("partner_id", "child_of", pid),
                       ("picking_type_code", "=", "incoming"), ("state", "!=", "cancel"),
                       ("create_date", ">=", f"{jour} 00:00:00")]], {"fields": ["name", "state"]})
            if not ins:
                bouts.append("❌ retour stock non créé"); ouverts.append("retour stock non créé")
            for r in ins:
                fait = r["state"] == "done"
                bouts.append(f"{'✅' if fait else '⏳'} retour {r['name']}{'' if fait else ' à réceptionner'}")
                if not fait:
                    ouverts.append(f"retour {r['name']} à réceptionner (logistique)")
        ico = "❌" if any(b.startswith("❌") for b in bouts) else "⏳" if ouverts else "✅"
        out.append((f"{ico} *{nom}* : " + " · ".join(bouts),
                    [f"*{nom}* : {', '.join(ouverts)}"] if ouverts else [],
                    sum(s["amount_untaxed"] for s in sos), sum(n["amount_untaxed"] for n in ncs), True))
    return out


def cellules(ligne):
    """Ligne texte -> [magasin, visite, commande, facture, note de credit, retour]."""
    m = re.match(r"(\S+) \*(.+?)\* : (.*)", ligne)
    ico, nom, reste = m.groups()
    if "passage impossible" in reste or "aucune trace" in reste:
        return [nom, f"{ico} {reste}", "–", "–", "–", "–"]
    c = {"v": [], "c": [], "f": [], "n": [], "r": []}
    for b in reste.split(" · "):
        for cle, mot in (("n", "note de crédit "), ("f", "facture "), ("r", "retour "), ("c", "commande "), ("v", "photo ")):
            if mot in b:
                x = b.replace(mot, "").replace(" Peppol OK", "").replace(" envoyée par Peppol", "")
                c[cle].append(x.replace("stock ", "").replace(" à réceptionner", ""))
                break
        else:                                   # « pas de commande », « livraison faite »
            c["c"].append("livraison" if "livraison" in b else "–")
    c["c"] = ["✅ " + x if re.match(r"S\d", x) else x for x in c["c"]]
    v = "❌ sans photo" if c["v"] else "✅"
    return [nom, v] + ["\n".join(c[k]) or "–" for k in ("c", "f", "n", "r")]


def tableau(entete, lignes):
    gras = lambda x: {"type": "rich_text", "elements": [{"type": "rich_text_section", "elements": [
        {"type": "text", "text": x, "style": {"bold": True}}]}]}
    return {"type": "table", "column_settings": [{"is_wrapped": True}] * len(entete),
            "rows": [[gras(x) for x in entete]] + [[{"type": "raw_text", "text": x} for x in l] for l in lignes]}


def section(x):
    return {"type": "section", "text": {"type": "mrkdwn", "text": x}}


def note(x):
    return {"type": "context", "elements": [{"type": "mrkdwn", "text": x}]}


def eur(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".") + " €"


def poster(token, texte, blocs=None, ts=None):
    """Publie, ou remplace le message ts. `texte` = version de secours (notifications)."""
    corps = {"channel": CANAL_PUBLICATION, "text": texte, "unfurl_links": False}
    if blocs:
        corps["blocks"] = blocs
    if ts:
        corps["ts"] = ts
    req = urllib.request.Request(f"https://slack.com/api/chat.{'update' if ts else 'postMessage'}",
        data=json.dumps(corps).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.loads(r.read())
    if not d.get("ok"):
        raise RuntimeError(f"{d.get('error')} {d.get('response_metadata', '')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--soir", action="store_true"); g.add_argument("--matin", action="store_true")
    ap.add_argument("--jour", help="AAAA-MM-JJ (defaut : aujourd'hui)")
    ap.add_argument("--poster", action="store_true")
    ap.add_argument("--remplacer", metavar="TS", help="met a jour un message deja poste")
    args = ap.parse_args()
    jour = date.fromisoformat(args.jour) if args.jour else date.today()
    cle = f"{'soir' if args.soir else 'matin'}|{jour}"
    try:
        etat = json.loads(ETAT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        etat = {}
    if args.poster and cle in etat and not args.remplacer:
        print(f"[=] deja poste : {cle}"); return

    plan = jours_planning()
    if args.soir:
        jours = [jour]
    else:
        jours = [j for j in sorted(plan) if max(DEBUT, jour - timedelta(days=7)) <= j < jour]
    jours = [j for j in jours if list(stops_controles(plan.get(j, [])))]
    if not jours:
        print("[*] aucune tournee a controler"); return

    uid = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/common").authenticate(ODOO_DB, ODOO_USER, ODOO_PWD, {})
    models = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/object", allow_none=True)
    def call(mo, me, a, k=None):
        return models.execute_kw(ODOO_DB, uid, ODOO_PWD, mo, me, a, k or {})

    def mail(sujet, texte):
        # Uniquement vers Nicolas (EMAIL_TO), jamais un client.
        i = call("mail.mail", "create", [{"subject": sujet, "email_to": EMAIL_TO, "email_from": EMAIL_TO,
                 "auto_delete": True, "body_html": "<p>" + html.escape(texte).replace("\n", "<br/>") + "</p>"}])
        try:
            call("mail.mail", "send", [[i]])
        except xmlrpc.client.Fault as e:
            if "marshal None" not in str(e):
                raise

    token = os.environ.get("SLACK_TOKEN") or token_depuis_claude()
    try:
        passages = passages_slack(token, jours[0])
    except SystemExit as e:              # jeton expire : sans les messages, tout sortirait en « oubli »
        print(e)
        if args.poster:
            mail(f"Teatower — check-list merch du {jour:%d/%m} non postée",
                 "Slack a refusé la connexion (jeton expiré) : la check-list n'a pas pu être faite.\n"
                 "Demande à Nira « check-list merch » pour la relancer.")
            etat[cle] = "mail"; ETAT.parent.mkdir(parents=True, exist_ok=True)
            ETAT.write_text(json.dumps(etat, indent=1), encoding="utf-8")
        return

    if args.soir:
        L = controler(call, jour, list(stops_controles(plan[jour])), passages, plan)
        ouverts = [o for x in L for o in x[1]]
        t = [f"📋 *Check-list merchandiser : {JOURS[jour.weekday()]} {jour:%d/%m}*",
             f"{len(L)} magasins prévus, {sum(x[4] for x in L)} visités · commandes {eur(sum(x[2] for x in L))} HT"
             f" · notes de crédit {eur(sum(x[3] for x in L))} HT", ""] + [x[0] for x in L]
        t += ["", f"*{len(ouverts)} magasin(s) avec un point à terminer*" if ouverts else "*Tout est en ordre* 👌"]
        blocs = [section("\n".join(t[:2])),
                 tableau(["Magasin", "Visite", "Commande", "Facture", "Note de crédit", "Retour stock"],
                         [cellules(x[0]) for x in L]),
                 note("✅ fait (facture et note de crédit : reçues par Peppol) · 📤 envoyé, Peppol doit confirmer · "
                      "⏳ à terminer · ❌ oubli · – rien à faire"),
                 section(t[-1] + "\n" + SIGNATURE)]
    else:
        t, rows = [], []
        for j in jours:
            o = [y for x in controler(call, j, list(stops_controles(plan[j])), passages, plan) for y in x[1]]
            if o:
                t += [f"*{JOURS[j.weekday()].capitalize()} {j:%d/%m}*"] + [f"• {y}" for y in o]
                rows += [[f"{JOURS[j.weekday()][:3]}. {j:%d/%m}"] + y.replace("*", "").split(" : ", 1) for y in o]
        if not t:
            print("[*] rien d'ouvert : pas de rappel"); return
        t = ["⏰ *Rappel : points merchandiser encore ouverts*"] + t
        blocs = [section(t[0]), tableau(["Jour", "Magasin", "À faire"], rows), section(SIGNATURE)]
    texte = "\n".join(t + [SIGNATURE])
    print(texte)
    for l in blocs[1]["rows"][1:]:
        print(" | ".join(x["text"].replace("\n", " + ") for x in l))
    if not args.poster:
        print("\n[A BLANC] ajouter --poster pour publier"); return
    try:
        try:
            poster(token, texte, blocs, args.remplacer)
        except RuntimeError as e:        # tableau refuse : on garde la version texte
            print(f"[!] tableau refuse ({e}) -> version texte")
            poster(token, texte, None, args.remplacer)
        etat[cle] = "slack"
    except Exception as e:
        print(f"[X] Slack : {e} -> mail"); mail(f"Teatower — check-list merch du {jour:%d/%m}", texte); etat[cle] = "mail"
    ETAT.parent.mkdir(parents=True, exist_ok=True)
    ETAT.write_text(json.dumps(etat, indent=1), encoding="utf-8")
    print(f"[+] publie : {etat[cle]}")


if __name__ == "__main__":
    main()
