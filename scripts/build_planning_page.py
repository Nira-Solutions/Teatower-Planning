# -*- coding: utf-8 -*-
"""
build_planning_page.py — Rendu ÉPURÉ du planning merchandiser (REGLES §8).

Génère planning/index.html à partir de données structurées par semaine/jour/stop.
Format épuré (Nicolas 10/06/2026) : PAS de récap/réflexion en haut, ligne magasin =
Heure+badge+SO · Nom+dernière SO · Adresse · Contact · [CONTROLE STOCK] · [METHODE
REASSORT] · [REGLE MAGASIN] (ces 3 uniquement si renseignés) · lien Google Maps.
Bandeau jour minimal (date, nb stops, zone, retour OK<=17:00).
Seul récap autorisé en tête de semaine : le tableau préparateur des boutiques Teatower
(jour de livraison Gilles + jour de préparation, sinon BPOST — demande Nicolas 29/10/2026).

Les 3 champs terrain viennent des tags Odoo (voir build_planning_pool.py) ; ici on
les passe explicitement par stop quand ils sont connus, sinon vides (=> non affichés).
"""
import re
from datetime import date, timedelta
from urllib.parse import quote
from pathlib import Path

BASE = "5377 Baillonville"
OUT = Path(__file__).resolve().parent.parent / "planning" / "index.html"


# Notes permanentes par magasin (pid Odoo) : affichées en tête des notes à CHAQUE passage.
NOTES_FIXES = {
    5878: "<strong>n</strong>",  # Carrefour Market Remouchamps (Nicolas 14/12/2026, REGLES §23)
    114681: "<strong>Vérifier le stock en réserve avant de remplir.</strong>",  # Delhaize Bouge (Nicolas 17/12/2026, REGLES §25)
    2952: "<strong>Stock à vérifier avant remplissage.</strong>",  # AD Delhaize Fernelmont (demande de Marie, Nicolas 21/12/2026, REGLES §26)
}


def note_fixe(s):
    m = re.search(r"#(\d+)", s.get("n", ""))
    return NOTES_FIXES.get(int(m.group(1)), "") if m else ""


def gmaps_one(dest):
    return f"https://www.google.com/maps/dir/?api=1&destination={quote(dest)}"


def gmaps_chain(addrs):
    return "https://www.google.com/maps/dir/" + "/".join(quote(a) for a in addrs)


def stop_html(s):
    badges = ""
    kind = s.get("k", "visite")
    if kind == "impl":
        badges += '<span class="badge badge-implantation">Implantation</span>'
    elif kind == "livr":
        badges += '<span class="badge" style="background:#0d6efd;color:#fff;">Livraison</span>'
    elif kind == "base":
        badges += '<span class="badge" style="background:#6c757d;color:#fff;">Retour entrepôt</span>'
    else:
        badges += '<span class="badge badge-visite">Visite</span>'
    for b in s.get("b", []):
        cls = "badge-overdue" if "OVERDUE" in b else "badge-priorite"
        badges += f' <span class="badge {cls}">{b}</span>'
    so = f'<span class="so">{s["so"]}</span>' if s.get("so") else ""
    # dernière SO badge
    lastso = ""
    if s.get("ls"):
        lastso = f' <span class="last-so last-so-{s.get("lsc","mid")}">{s["ls"]}</span>'
    fields = ""
    if note_fixe(s):
        fields += f'<div class="opnote">{note_fixe(s)}</div>'
    if s.get("note"):
        fields += f'<div class="opnote">{s["note"]}</div>'
    if s.get("st"):
        fields += f'<div class="field field-stock"><span class="lbl">CONTROLE STOCK :</span> {s["st"]}</div>'
    if s.get("re"):
        fields += f'<div class="field field-reassort"><span class="lbl">METHODE REASSORT :</span> {s["re"]}</div>'
    if s.get("rg"):
        fields += f'<div class="field field-regle"><span class="lbl">REGLE MAGASIN :</span> {s["rg"]}</div>'
    contact = f'<div class="contact-badge">{s["c"]}</div>' if s.get("c") else ""
    return f"""  <div class="visit">
    <div class="visit-header">
      <span><span class="time">{s["t"]}</span> {badges}</span>
      {so}
    </div>
    <div class="client">{s["n"]}{lastso}</div>
    <div class="addr">{s["a"]}</div>
    {contact}
    {fields}
    <div class="route"><a href="{gmaps_one(s["a"])}" target="_blank">Itinéraire Google Maps</a></div>
  </div>
"""


def day_html(d):
    # Journée sans tournée (jour off, férié, permutation) : pas de bandeau retour,
    # pas de lien Maps — juste le motif, pour que Gilles ne cherche pas une liste.
    if not d["stops"]:
        msg = d.get("off", "Pas de tournée ce jour.")
        return f"""<div class="day">
  <div class="day-header"><span>{d["h"]} — {d["sub"]}</span></div>
  <div class="dayoff">{msg}</div>
</div>
"""
    stops = "".join(stop_html(s) for s in d["stops"])
    route = ""
    # Journée qui ne finit pas à la base (salon, montage…) : 'end' = (adresse, libellé),
    # 'off' = motif affiché sous les stops.
    end = d.get("end")
    lim = d.get("lim", "17:00")  # 15:30 dès S49 : camionnette à Marvin (boutiques, fin de journée)
    head = f'arrivée {end[1]} {d.get("ret","?")}' if end else f'retour {d.get("ret","?")} OK ≤{lim}'
    if not d.get("ret"):  # horaire libre (préparation + livraisons) : pas d'heure de retour
        head = "horaire libre"
    off = f'  <div class="dayoff">{d["off"]}</div>\n' if d.get("off") else ""
    if d.get("evening"):
        off += (f'  <div class="dayoff" style="background:#eef2ff;border-left:4px solid #4c6ef5;'
                f'color:#364fc7">{d["evening"]}</div>\n')
    if d.get("addrs"):
        chain = gmaps_chain([BASE] + d["addrs"] + [end[0] if end else BASE])
        fin = (f'arrivée {end[1]} <strong>{d.get("ret","?")}</strong>' if end
               else f'retour Baillonville <strong>{d.get("ret","?")}</strong> ✓ ≤{lim}')
        route = (f'  <div class="dayroute"><strong>Trajet complet :</strong> ~{d.get("km","?")} km · '
                 f'{fin} · '
                 f'<a href="{chain}" target="_blank">🗺️ Google Maps tournée complète</a></div>\n')
    return f"""<div class="day">
  <div class="day-header"><span>{d["h"]} — {d["sub"]}</span><span class="zone">{d["zone"]} · {head}</span></div>
{stops}{route}{off}</div>
"""


BOUTIQUES = ["Namur", "Liège", "Rocourt", "Waterloo"]
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]


def boutiques_html(w):
    """Récap préparateur : jour de livraison de chaque boutique Teatower par Gilles et
    jour de préparation du colis (jour ouvré précédent). Absente du planning => BPOST."""
    m = re.search(r"20\d\d", w.get("title", ""))
    year = int(m.group()) if m else date.today().year
    rows = []
    for b in BOUTIQUES:
        cells = []
        for d in w["days"]:
            if any(s["n"].startswith(f"Boutique Teatower {b}") for s in d["stops"]):
                dd, mm = re.search(r"(\d\d)/(\d\d)", d["h"]).groups()
                prep = date(year, int(mm), int(dd)) - timedelta(days=1)
                while prep.weekday() >= 5:
                    prep -= timedelta(days=1)
                cells.append(f'livré par Gilles le <strong>{d["h"]}</strong> → préparer le '
                             f'<strong>{JOURS[prep.weekday()]} {prep:%d/%m}</strong>')
        txt = (" · ".join(cells) if cells
               else w.get("bt_txt", {}).get(b) or '📮 <strong>Expédition via BPOST</strong>')
        rows.append(f'<tr><td>Boutique {b}</td><td>{txt}</td></tr>')
    return ('<div class="boutiques"><div class="bt-title">📦 Boutiques Teatower — préparation des colis</div>'
            f'<table>{"".join(rows)}</table></div>\n')


def week_html(w):
    note = f'<div class="weeknote">{w["note"]}</div>\n' if w.get("note") else ""
    days = "".join(day_html(d) for d in w["days"])
    disp = "" if w.get("active") else ' style="display:none;"'
    return (f'<div id="{w["id"]}"{disp}>\n<h2 class="section-title">{w["title"]}</h2>\n'
            f'{boutiques_html(w)}{note}{days}</div><!-- /{w["id"]} -->\n')


CSS = """  :root { --primary: #2d6a4f; --accent: #40916c; --warn: #e76f51; --bg: #f8f9fa; --card: #fff; --text: #212529; }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); padding: 1rem; max-width: 900px; margin: 0 auto; }
  h1 { color: var(--primary); font-size: 1.4rem; margin-bottom: .3rem; }
  .subtitle { color: #666; font-size: .9rem; margin-bottom: 1rem; }
  .week-nav { display: flex; gap: .5rem; margin-bottom: 1.2rem; flex-wrap: wrap; }
  .week-btn { padding: .5rem 1rem; border-radius: 6px; border: 2px solid var(--primary); background: var(--card); color: var(--primary); font-weight: 600; cursor: pointer; text-decoration: none; font-size: .85rem; }
  .week-btn.active { background: var(--primary); color: #fff; }
  .section-title { font-size: 1.2rem; color: var(--primary); margin: 1rem 0 .5rem; border-bottom: 2px solid var(--accent); padding-bottom: .3rem; }
  .boutiques { background: var(--card); border: 2px solid var(--accent); border-radius: 8px; padding: .5rem .8rem; margin-bottom: .8rem; font-size: .85rem; }
  .boutiques .bt-title { font-weight: 700; color: var(--primary); margin-bottom: .3rem; }
  .boutiques table { width: 100%; border-collapse: collapse; }
  .boutiques td { padding: .25rem .3rem; border-top: 1px solid #eee; vertical-align: top; }
  .boutiques td:first-child { font-weight: 600; white-space: nowrap; width: 9rem; }
  .weeknote { font-size: .82rem; color: #555; background: #eef6f1; border-left: 3px solid var(--accent); padding: .4rem .7rem; border-radius: 0 4px 4px 0; margin-bottom: 1rem; }
  .day { background: var(--card); border-radius: 10px; box-shadow: 0 1px 3px rgba(0,0,0,.1); margin-bottom: 1rem; overflow: hidden; }
  .day-header { background: var(--primary); color: #fff; padding: .6rem 1rem; font-weight: 600; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: .3rem; }
  .day-header .zone { font-weight: 400; font-size: .82rem; opacity: .85; }
  .visit { padding: .7rem 1rem; border-bottom: 1px solid #eee; }
  .visit:last-child { border-bottom: none; }
  .visit-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: .3rem; }
  .time { font-weight: 600; color: var(--primary); min-width: 110px; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: .7rem; font-weight: 600; text-transform: uppercase; }
  .badge-implantation { background: #e76f51; color: #fff; }
  .badge-visite { background: #2a9d8f; color: #fff; }
  .badge-overdue { background: #e63946; color: #fff; margin-left: 2px; }
  .badge-priorite { background: #6610f2; color: #fff; margin-left: 2px; }
  .so { color: var(--accent); font-size: .85rem; font-weight: 600; }
  .client { font-weight: 600; margin-top: .25rem; }
  .last-so { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: .72rem; font-weight: 600; margin-left: 6px; vertical-align: middle; }
  .last-so::before { content: "🛒 "; font-weight: 400; opacity: .8; }
  .last-so-fresh { background: #d3f9d8; color: #2b8a3e; }
  .last-so-mid { background: #fff3bf; color: #b08400; }
  .last-so-stale { background: #ffe0e0; color: #c92a2a; }
  .last-so-never { background: #e9ecef; color: #495057; }
  .addr { font-size: .85rem; color: #555; margin-top: .3rem; }
  .contact-badge { background: #e7f5ff; border-left: 4px solid #1971c2; padding: .35rem .7rem; margin: .35rem 0; font-size: .88rem; border-radius: 0 4px 4px 0; color: #1864ab; font-weight: 600; }
  .contact-badge::before { content: "👤 "; }
  .opnote { font-size: .84rem; color: #d9480f; background: #fff4e6; border-left: 4px solid #e8590c; padding: .3rem .6rem; margin: .25rem 0; border-radius: 0 4px 4px 0; }
  .field { font-size: .85rem; padding: .3rem .6rem; margin: .25rem 0; border-radius: 0 4px 4px 0; font-weight: 600; }
  .field .lbl { font-weight: 700; }
  .field-stock { background: #fff4e6; border-left: 4px solid #e8590c; color: #d9480f; }
  .field-stock::before { content: "📦 "; }
  .field-reassort { background: #f3f0ff; border-left: 4px solid #7048e8; color: #6741d9; }
  .field-reassort::before { content: "🔫 "; }
  .field-regle { background: #fff0f6; border-left: 4px solid #c2255c; color: #a61e4d; }
  .field-regle::before { content: "⚠️ "; }
  .route { margin-top: .35rem; font-size: .83rem; }
  .route a { color: var(--primary); font-weight: 600; text-decoration: none; }
  .route a::before { content: "🗺️ "; }
  .dayoff { padding: .8rem 1rem; font-size: .88rem; color: #495057; background: #f1f3f5; font-weight: 600; }
  .dayoff::before { content: "🚫 "; }
  .dayroute { background: #e9ecef; padding: .5rem 1rem; font-size: .83rem; margin-top: .3rem; border-radius: 6px; }
  .dayroute a { color: var(--primary); font-weight: 600; text-decoration: none; }
  @media(max-width:600px) { .visit-header { flex-direction: column; align-items: flex-start; } }"""


def build(weeks):
    nav = '<a class="week-btn" href="contacts.html">📇 Contacts &amp; délais</a>\n'
    for w in weeks:
        cls = "week-btn active" if w.get("active") else "week-btn"
        nav += f'  <a class="{cls}" href="#{w["id"]}" onclick="showWeek(\'{w["id"]}\')">{w["nav"]}</a>\n'
    body = "".join(week_html(w) for w in weeks)
    ids = [w["id"] for w in weeks]
    js = f"""<script>
var WEEKS = {ids};
function showWeek(id) {{
  WEEKS.forEach(function(w){{ var el=document.getElementById(w); if(el) el.style.display = (w===id)?'block':'none'; }});
  document.querySelectorAll('.week-nav a').forEach(function(a){{ a.classList.remove('active'); }});
  var btn = document.querySelector('.week-nav a[href="#'+id+'"]'); if(btn) btn.classList.add('active');
  if(history.replaceState) history.replaceState(null,'','#'+id);
}}
window.addEventListener('DOMContentLoaded', function(){{
  var h = location.hash.replace('#',''); if(WEEKS.indexOf(h)>=0) showWeek(h);
}});
</script>"""
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Planning Merchandiser — Teatower</title>
<style>
{CSS}
</style>
</head>
<body>
<h1>Planning Merchandiser — Teatower</h1>
<p class="subtitle">Merchandiser : Gilles · Base : Baillonville (5377) · Horaire : 08h30 – 17h00</p>
<div class="week-nav">
  {nav}</div>
{body}
{js}
</body>
</html>
"""


def check_pools_exclusifs(weeks):
    """GARDE-FOU pools exclusifs (REGLES §12) : aucun magasin merch ne doit etre
    dans le pool televente (Vanessa), SAUF les implantations (k='impl', toujours
    physiques). Extrait le #pid du nom de chaque stop et le compare au dernier
    televente_pool_*.csv. Affiche un WARNING bloquant a l'oeil."""
    import csv, os, re
    from glob import glob
    # Les pools ont ete ecrits tantot dans Teatower/data, tantot dans
    # Teatower-Planning/data (2 clones, cf. memoire planning_pull_avant_generation).
    # Pointer un seul dossier en dur, c'est lire un pool perime sans s'en rendre
    # compte : le 17/09/2026 le garde-fou validait sur le pool du 11/09 et ne
    # voyait pas la bascule des pharmacies. On scanne les DEUX et on prend le
    # fichier le plus recent.
    repo = OUT.resolve().parent.parent
    data_dirs = [repo / "data", repo.parent / "Teatower" / "data"]
    csvs = []
    for d in data_dirs:
        csvs += glob(str(d / "televente_pool_*.csv"))
    if not csvs:
        print("[!] pas de televente_pool_*.csv -> garde-fou non applique")
        return
    # tri sur la date portee par le NOM (televente_pool_YYYY-MM-DD.csv)
    csvs = sorted(csvs, key=lambda p: os.path.basename(p))
    tv = set()
    with open(csvs[-1], encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                tv.add(int(row["pid"]))
            except (KeyError, ValueError):
                pass
    pid_re = re.compile(r"#(\d+)")
    bad = []
    for w in weeks:
        for d in w["days"]:
            for s in d["stops"]:
                if s.get("k") == "impl":
                    continue  # implantation = toujours merch
                m = pid_re.search(s.get("n", ""))
                if m and int(m.group(1)) in tv:
                    bad.append(f"{w['id']}/{d['h']}: {s['n']}")
    if bad:
        print(f"[!!!] {len(bad)} magasin(s) MERCH presents dans le pool TELEVENTE "
              f"(a retirer -> Vanessa, REGLES §12) :")
        for b in bad:
            print(f"      - {b}")
    else:
        print(f"[OK] garde-fou pools exclusifs : aucun magasin merch en televente ({csvs[-1].split('/')[-1]})")


def semaines_affichees(weeks, today=None):
    """Page publiée = semaine en cours + les 2 suivantes, rien d'autre (Nicolas 28/12/2026).
    planning_data.WEEKS garde l'historique : les contrôles de visites en ont besoin."""
    today = today or date.today()
    lundi = today - timedelta(days=today.weekday())
    out = []
    for w in weeks:
        jj, mm = map(int, re.search(r"(\d\d)/(\d\d)", w["days"][0]["h"]).groups())
        d = min((date(y, mm, jj) for y in (today.year - 1, today.year, today.year + 1)),
                key=lambda x: abs((x - today).days))
        ecart = (d - timedelta(days=d.weekday()) - lundi).days // 7
        if 0 <= ecart <= 2:
            out.append(dict(w, active=ecart == 0))
    return out


def main():
    from planning_data import WEEKS
    WEEKS = semaines_affichees(WEEKS)
    check_pools_exclusifs(WEEKS)
    html = build(WEEKS)
    OUT.write_text(html, encoding="utf-8")
    n = sum(len(d["stops"]) for w in WEEKS for d in w["days"])
    print(f"[+] {OUT} écrit — {len(WEEKS)} semaines, {n} stops")


if __name__ == "__main__":
    main()
