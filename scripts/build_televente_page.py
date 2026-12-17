"""
build_televente_page.py — Page HTML du planning TELEVENTE (Vanessa).

2 onglets :
  - "Planning" : vue HEBDO (Lun-Ven, ~9 appels/jour), recalee par les issues
    d'appel Odoo (tags [APPEL ... REFUS|NRP]) + suivi post-implantation J+15
    (tag [IMPL date] -> 1er appel a impl+15 au lieu de 28).
  - "Contacts" : liste de TOUS les GMS du pool avec personne de contact, tel,
    email (filtre de recherche).

Lit le dernier televente_pool_*.csv (build_televente_pool.py).
Aucune ecriture Odoo, aucun mail, aucun calendrier.
Sortie : OneDrive/Teatower-Planning/televente/index.html
"""

import csv
import html
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
# Repo-relatif (comme build_planning_page.py) : le clone courant est celui qu'on
# commit/push. Un chemin absolu vers l'autre clone ecrivait dans un dossier peri
# me -> page jamais publiee.
OUT = Path(__file__).resolve().parent.parent / "televente" / "index.html"
DORMANT_THRESHOLD = 90
DAILY = 6  # capacite Vanessa : 1h/jour @ 10 min/appel (regle Nicolas 09/06/2026)
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
JOURS_FR = JOURS + ["Samedi", "Dimanche"]
import sys as _sys  # noqa: E402
_sys.path.insert(0, str(Path(__file__).resolve().parent))
# Urgences « responsable absent a la visite » -> appel le jour ouvre suivant
# (regle 04/11/2026, cf. televente_urgences.py). Feries : source unique.
from televente_urgences import FERIES_BE, charger as charger_urgences  # noqa: E402

CSS = """
  :root { --primary:#7b2d6a; --accent:#b5179e; --warn:#e76f51; --bg:#f8f9fa; --card:#fff; --text:#212529; }
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:'Segoe UI',system-ui,sans-serif; background:var(--bg); color:var(--text); padding:1rem; max-width:920px; margin:0 auto; }
  h1 { color:var(--primary); font-size:1.5rem; margin-bottom:.3rem; }
  .subtitle { color:#666; font-size:.9rem; margin-bottom:1rem; }
  .tabs { display:flex; gap:.5rem; margin-bottom:1.2rem; }
  .tab-btn { padding:.5rem 1.1rem; border-radius:6px; border:2px solid var(--primary); background:var(--card); color:var(--primary); font-weight:600; cursor:pointer; font-size:.9rem; }
  .tab-btn.active { background:var(--primary); color:#fff; }
  .view { display:none; }
  .view.active { display:block; }
  .summary { display:grid; grid-template-columns:repeat(auto-fit,minmax(120px,1fr)); gap:.5rem; margin-bottom:1.2rem; }
  .summary-card { background:var(--primary); color:#fff; border-radius:8px; padding:.8rem; text-align:center; }
  .summary-card .num { font-size:1.7rem; font-weight:700; }
  .summary-card .label { font-size:.7rem; text-transform:uppercase; opacity:.85; }
  .alert { background:#fff3cd; border-left:4px solid var(--warn); padding:.6rem 1rem; margin-bottom:.8rem; border-radius:0 6px 6px 0; font-size:.85rem; }
  .alert strong { color:var(--warn); }
  .rules { background:#f3e8f1; border-left:4px solid var(--accent); padding:.6rem 1rem; margin-bottom:1rem; border-radius:0 6px 6px 0; font-size:.82rem; color:#6a1b5a; }
  .rules code { background:#fff; padding:1px 5px; border-radius:3px; }
  .section-title { font-size:1.2rem; color:var(--primary); margin:1.6rem 0 .5rem; border-bottom:2px solid var(--accent); padding-bottom:.3rem; }
  .day { background:var(--card); border-radius:10px; box-shadow:0 1px 3px rgba(0,0,0,.1); margin-bottom:1rem; overflow:hidden; }
  .day-header { background:var(--primary); color:#fff; padding:.6rem 1rem; font-weight:600; display:flex; justify-content:space-between; align-items:center; }
  .day-header .cnt { font-weight:400; font-size:.85rem; opacity:.85; }
  .day-ferie { background:#495057; }
  .dispo { background:#fff; color:var(--primary); border-radius:12px; padding:2px 10px; font-size:.8rem; font-weight:700; margin-left:.5rem; white-space:nowrap; }
  .dispo-box { background:#e8f4fd; border-left:4px solid #1971c2; padding:.6rem 1rem; margin-bottom:1rem; border-radius:0 6px 6px 0; font-size:.88rem; color:#1864ab; }
  .dispo-box ul { display:flex; flex-wrap:wrap; gap:.3rem 1.2rem; list-style:none; margin-top:.3rem; }
  .call { padding:.6rem 1rem; border-bottom:1px solid #eee; }
  .call:last-child { border-bottom:none; }
  .call.impl { background:#fff7f0; border-left:4px solid #fd7e14; }
  .call.relais { background:#eef6ff; border-left:4px solid #1c7ed6; }
  .badge-relais { background:#1c7ed6; color:#fff; }
  .call-header { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:.3rem; }
  .rank { font-weight:700; color:var(--primary); }
  .client { font-weight:600; }
  .badge { display:inline-block; padding:2px 8px; border-radius:4px; font-size:.7rem; font-weight:600; text-transform:uppercase; margin-left:4px; }
  .badge-retard { background:#e63946; color:#fff; }
  .badge-bientot { background:#f4a261; color:#fff; }
  .badge-petit { background:#2a9d8f; color:#fff; }
  .badge-loin { background:#264653; color:#fff; }
  .badge-nrp { background:#6c757d; color:#fff; }
  .badge-ok { background:#2b8a3e; color:#fff; }
  .badge-refus { background:#a61e4d; color:#fff; }
  .badge-impl { background:#fd7e14; color:#fff; }
  .badge-prio { background:#c1121f; color:#fff; }
  .call.prio { border-left:5px solid #c1121f; background:#fff5f5; }
  .call.urg { border-left:6px solid #d00000; background:#ffecec; }
  .badge-urg { background:#d00000; color:#fff; }
  .urg-why { font-size:.84rem; color:#9d0208; font-weight:600; margin:.25rem 0 .1rem; }
  .urg-box { background:#ffecec; border:2px solid #d00000; border-radius:8px; padding:.6rem 1rem; margin-bottom:1rem; font-size:.86rem; }
  .urg-box h3 { color:#d00000; font-size:1rem; margin-bottom:.35rem; }
  .urg-box li { margin:.15rem 0 .15rem 1.1rem; }
  .prio-why { font-size:.82rem; color:#c1121f; font-weight:600; margin:.2rem 0 .1rem; }
  .meta { font-size:.82rem; color:#555; margin-top:.35rem; line-height:1.5; }
  .meta strong { color:var(--text); }
  .contact-badge { background:#fde7f5; border-left:4px solid var(--accent); padding:.35rem .7rem; margin:.35rem 0; font-size:.9rem; border-radius:0 4px 4px 0; color:#7b2d6a; font-weight:600; }
  .contact-badge::before { content:"\\1F4DE  "; }
  .refs { background:#eef6f5; padding:.35rem .6rem; margin-top:.35rem; font-size:.8rem; border-radius:4px; color:#1d6f63; }
  .refs::before { content:"\\1F4E6 Refs habituelles : "; font-weight:600; opacity:.8; }
  .recap { background:var(--card); border-radius:8px; padding:.5rem 1rem; margin-bottom:.5rem; font-size:.85rem; box-shadow:0 1px 2px rgba(0,0,0,.08); }
  .filter { width:100%; padding:.55rem .8rem; font-size:.95rem; border:2px solid #ddd; border-radius:8px; margin-bottom:.8rem; }
  table.contacts { width:100%; border-collapse:collapse; font-size:.83rem; background:var(--card); border-radius:8px; overflow:hidden; box-shadow:0 1px 3px rgba(0,0,0,.1); }
  table.contacts th { background:var(--primary); color:#fff; text-align:left; padding:.5rem .6rem; font-size:.74rem; text-transform:uppercase; }
  table.contacts td { padding:.45rem .6rem; border-bottom:1px solid #eee; vertical-align:top; }
  table.contacts tr:hover td { background:#faf0f7; }
  .cname { font-weight:600; }
  .cmiss { color:#c92a2a; font-style:italic; }
  @media(max-width:600px){ .call-header{ flex-direction:column; align-items:flex-start; } table.contacts{ font-size:.75rem; } }
"""

JS = """
function showTab(t){
  document.querySelectorAll('.view').forEach(v=>v.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b=>b.classList.remove('active'));
  document.getElementById('view-'+t).classList.add('active');
  document.getElementById('tab-'+t).classList.add('active');
}
function filterContacts(){
  var q=document.getElementById('cfilter').value.toLowerCase();
  document.querySelectorAll('#ctable tbody tr').forEach(function(tr){
    tr.style.display = tr.innerText.toLowerCase().indexOf(q)>-1 ? '' : 'none';
  });
}
"""


def esc(s):
    return html.escape(str(s)) if s else ""


def pdate(s):
    return date.fromisoformat(s) if s else None


def maps_link(r):
    q = ", ".join(x for x in [r.get("street"), r.get("zip"), r.get("city")] if x)
    return "https://www.google.com/maps/search/?api=1&query=" + esc(q.replace(" ", "+"))


def render_call(r, rank):
    overdue = r["overdue_days"]
    if r.get("suivi_impl"):
        badge = f'<span class="badge badge-impl">📍 suivi implant. J+15</span>'
    elif overdue > 0:
        badge = f'<span class="badge badge-retard">retard {overdue}j</span>'
    else:
        badge = f'<span class="badge badge-bientot">dû dans {-overdue}j</span>'
    motif = '<span class="badge badge-petit">petit assort.</span>' if "petit" in r["reason"] else ""
    if "eloigne" in r["reason"]:
        motif += f'<span class="badge badge-loin">{r["dist_km"]} km</span>'
    nrp_flag = '<span class="badge badge-nrp">déjà NRP</span>' if r.get("_nrp_prev") else ""
    prio = r.get("priorite") or ""
    prio_badge = '<span class="badge badge-prio">⚠️ prioritaire</span>' if prio else ""

    cname = r.get("contact_name") or ""
    tel = r.get("contact_phone") or r["phone"] or r["mobile"] or ""
    cmail = r.get("contact_email") or r["email"] or ""
    who = (f'{esc(cname)}' + (f' <span style="font-weight:400">({esc(r["contact_function"])})</span>' if r.get("contact_function") else '') + ' — ') if cname else ''
    if tel or cmail:
        contact = f'<div class="contact-badge">{who}{esc(tel)}' + (f' &nbsp;|&nbsp; {esc(cmail)}' if cmail else '') + '</div>'
    else:
        contact = '<div class="contact-badge" style="color:#c92a2a">☎️ CONTACT MANQUANT — à compléter dans Odoo</div>'
    refs = f'<div class="refs">{esc(r["top_products"])}</div>' if r["top_products"] else ""
    adr = ", ".join(x for x in [r.get("street"), r.get("zip"), r.get("city")] if x)
    impl_line = (f'🆕 Implanté le <strong>{esc(r["impl_date"])}</strong> — appel de suivi (besoin de réassort ?)<br>'
                 if r.get("suivi_impl") else '')
    prio_line = f'<div class="prio-why">⚠️ PRIORITAIRE — {esc(prio)}</div>' if prio else ""
    cls = "call prio" if prio else ("call impl" if r.get("suivi_impl") else "call")
    return f"""
  <div class="{cls}">
    <div class="call-header">
      <span><span class="rank">{rank}.</span> <span class="client">{esc(r['magasin'])}</span> <span style="color:#999;font-size:.78rem">#{r['pid']}</span></span>
      <span>{prio_badge}{badge}{motif}{nrp_flag}</span>
    </div>
    {prio_line}
    {contact}
    <div class="meta">
      {impl_line}📍 <a href="{maps_link(r)}" target="_blank">{esc(adr)}</a> &nbsp;·&nbsp; {esc(r['dist_km'])} km<br>
      🛒 Dernière cmd : <strong>{esc(r['last_order'])}</strong> ({r['days_since']}j) &nbsp;·&nbsp;
      cadence cible : <strong>{r['target_interval']}j</strong> &nbsp;·&nbsp; {esc(r['n_refs'])} réfs &nbsp;·&nbsp; CA {esc(r['avg_mois'])}€/mois
    </div>
    {refs}
  </div>"""


def render_urgence(u, rank):
    """Carte d'appel URGENT : le merch n'a pas trouve le responsable."""
    vis = date.fromisoformat(u["visite"])
    who = ""
    if u.get("contact_name"):
        who = esc(u["contact_name"]) + (
            f' <span style="font-weight:400">({esc(u["contact_function"])})</span>'
            if u.get("contact_function") else "") + " — "
    if u.get("phone") or u.get("email"):
        contact = (f'<div class="contact-badge">{who}{esc(u.get("phone"))}'
                   + (f' &nbsp;|&nbsp; {esc(u["email"])}' if u.get("email") else "") + "</div>")
    else:
        contact = '<div class="contact-badge" style="color:#c92a2a">☎️ CONTACT MANQUANT — à compléter dans Odoo</div>'
    retard = '<span class="badge badge-retard">en retard</span>' if u.get("en_retard") else ""
    adr = ", ".join(x for x in [u.get("street"), u.get("zip"), u.get("city")] if x)
    return f"""
  <div class="call urg">
    <div class="call-header">
      <span><span class="rank">{rank}.</span> <span class="client">{esc(u['magasin'])}</span> <span style="color:#999;font-size:.78rem">#{u['pid']}</span></span>
      <span><span class="badge badge-urg">🚨 urgent</span>{retard}</span>
    </div>
    <div class="urg-why">🚨 Visite merch du {vis.strftime('%d/%m')} : responsable absent — l'appeler pour la commande / la décision.</div>
    {contact}
    <div class="meta">💬 « {esc(u.get('extrait'))} »<br>📍 <a href="{maps_link(u)}" target="_blank">{esc(adr)}</a></div>
  </div>"""


def render_contacts(rows):
    out = ['<input class="filter" id="cfilter" onkeyup="filterContacts()" placeholder="🔎 Filtrer (magasin, contact, ville, tél…)">']
    out.append(f'<p style="font-size:.82rem;color:#666;margin-bottom:.6rem">{len(rows)} magasins GMS suivis par Vanessa (pool télévente).</p>')
    out.append('<table class="contacts" id="ctable"><thead><tr>'
               '<th>Magasin</th><th>Contact</th><th>Fonction</th><th>Tél</th><th>Email</th>'
               '<th>Ville</th><th>km</th><th>Réfs</th><th>Dernière cmd</th></tr></thead><tbody>')
    for r in sorted(rows, key=lambda r: r["magasin"].lower()):
        cname = r.get("contact_name") or '<span class="cmiss">à compléter</span>'
        tel = r.get("contact_phone") or r["phone"] or r["mobile"] or '<span class="cmiss">?</span>'
        cmail = r.get("contact_email") or r["email"] or ""
        out.append(f'<tr><td class="cname">{esc(r["magasin"])} <span style="color:#aaa">#{r["pid"]}</span></td>'
                   f'<td>{cname if cname.startswith("<") else esc(cname)}</td>'
                   f'<td>{esc(r.get("contact_function"))}</td>'
                   f'<td>{tel if tel.startswith("<") else esc(tel)}</td>'
                   f'<td>{esc(cmail)}</td>'
                   f'<td>{esc(r["city"])}</td><td>{esc(r["dist_km"])}</td><td>{esc(r["n_refs"])}</td>'
                   f'<td>{esc(r["last_order"])}</td></tr>')
    out.append('</tbody></table>')
    return "".join(out)


# APPELS RELAIS (REGLES §20, Nicolas 20/11/2026) : les magasins MEDIUM et LOW
# restent suivis par le merch (Gilles) mais ne sont plus visites que tous les 60 j
# (MEDIUM) ou 90 j (LOW). Entre deux visites, Vanessa les appelle pour verifier le
# rayon et prendre une commande :
#   MEDIUM -> 1 appel a J+30 apres la derniere visite
#   LOW    -> 2 appels, a J+30 et J+60
# Pas d'appel si une visite merch tombe dans les 7 jours, ou si un [APPEL ...] a deja
# ete note pour ce relais. Les magasins restent dans le pool MERCH (pas de bascule).
RELAIS_JOURS = {"MEDIUM": (30,), "LOW": (30, 60)}


def relais_merch(fri, exclude):
    pools = sorted(DATA.glob("planning_pool_*.csv"))
    if not pools:
        return []
    out = []
    for r in csv.DictReader(pools[-1].open(encoding="utf-8")):
        cl = r.get("classe", "")
        if r.get("statut") != "Actif" or cl not in RELAIS_JOURS or r["pid"] in exclude:
            continue
        lv = pdate(r.get("last_visit"))
        if not lv:
            continue
        nv = pdate(r.get("next_visit"))
        if nv and nv <= fri + timedelta(days=7):
            continue  # visite merch imminente : pas de double contact
        dues = [lv + timedelta(days=j) for j in RELAIS_JOURS[cl] if lv + timedelta(days=j) <= fri]
        if not dues:
            continue
        d = max(dues)
        la = pdate(r.get("last_appel"))
        if la and la >= d - timedelta(days=3):
            continue  # relais deja fait
        r["_relais_due"] = d
        r["_relais_n"] = len(dues)
        r["_since_visit"] = (fri - lv).days
        out.append(r)
    out.sort(key=lambda r: (0 if r["classe"] == "MEDIUM" else 1, r["_relais_due"]))
    return out


def render_relais(r, rank):
    tel = r.get("phone") or ""
    mail = r.get("email") or ""
    contact = (f'<div class="contact-badge">{esc(tel)}' + (f' &nbsp;|&nbsp; {esc(mail)}' if mail else '') + '</div>'
               if tel or mail else
               '<div class="contact-badge" style="color:#c92a2a">☎️ CONTACT MANQUANT — à compléter dans Odoo</div>')
    adr = ", ".join(x for x in [r.get("street"), r.get("zip"), r.get("city")] if x)
    nv = pdate(r.get("next_visit"))
    lab = f'relais {r["classe"]}' + (f' n°{r["_relais_n"]}' if r["classe"] == "LOW" else "")
    return f"""
  <div class="call relais">
    <div class="call-header">
      <span><span class="rank">{rank}.</span> <span class="client">{esc(r.get('display_name') or r['store_name'])}</span> <span style="color:#999;font-size:.78rem">#{r['pid']}</span></span>
      <span><span class="badge badge-relais">🔁 {esc(lab)}</span></span>
    </div>
    {contact}
    <div class="meta">
      🔁 <strong>Appel relais merch</strong> — dernier passage il y a <strong>{r['_since_visit']}j</strong>, prochaine visite merch ~{nv.strftime('%d/%m') if nv else '?'}.
      Vérifier le rayon (trous ? ruptures ?) et proposer une commande de réassort.<br>
      📍 <a href="{maps_link(r)}" target="_blank">{esc(adr)}</a>
    </div>
  </div>"""


def merch_pids_semaine(week_id):
    """pids (#xxx) des stops du planning merch de la semaine (planning_data.py)."""
    import re
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import planning_data
    except ImportError:
        return set()
    pids = set()
    for wk in planning_data.WEEKS:
        if wk.get("id") != week_id:
            continue
        for day in wk["days"]:
            for s in day.get("stops", []):
                pids.update(re.findall(r"\(#(\d+)\)", s.get("n", "")))
    return pids


def main():
    cands = sorted(DATA.glob("televente_pool_*.csv"))
    csv_path = cands[-1]
    stamp = csv_path.stem.replace("televente_pool_", "")
    today = date.fromisoformat(stamp)
    # Semaine cible : par defaut la semaine du pool ; override par argv[1] (date ISO
    # dans la semaine voulue) -> permet de generer "la semaine a venir".
    import re
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--semaine-actuelle":
        # Regeneration quotidienne (urgences) : on garde la semaine deja publiee.
        anchor = today
        try:
            m = re.search(r"Semaine S\d+ \((\d{2})/(\d{2})–", OUT.read_text(encoding="utf-8"))
            if m:
                ref = date.today()
                anchor = min((date(y, int(m.group(2)), int(m.group(1)))
                              for y in (ref.year - 1, ref.year, ref.year + 1)),
                             key=lambda x: abs((x - ref).days))
        except OSError:
            pass
    else:
        anchor = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else today
    mon = anchor - timedelta(days=anchor.weekday())
    fri = mon + timedelta(days=4)
    iso_week = anchor.isocalendar()[1]
    in_week = lambda d: d is not None and mon <= d <= fri

    rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
    for r in rows:
        r["overdue_days"] = int(r["overdue_days"])
        r["_next"] = pdate(r["next_call"])
        r["_lo"] = pdate(r["last_order"])
        r["_refus"] = pdate(r.get("last_refus"))
        r["_nrp"] = pdate(r.get("last_nrp"))

    commande_wk = [r for r in rows if in_week(r["_lo"])]
    refus_wk = [r for r in rows if in_week(r["_refus"])]
    nrp_wk = [r for r in rows if in_week(r["_nrp"])]
    handled = {id(r) for r in commande_wk + refus_wk}
    nrp_ids = {id(r) for r in nrp_wk}

    # Passage merch ponctuel (reprise glaces, mise en place Noel...) sur un magasin
    # du pool televente : pas d'appel la meme semaine -> pas de double contact.
    merch_pids = merch_pids_semaine(f"s{iso_week}")
    passage_merch = [r for r in rows if r["pid"] in merch_pids]
    if passage_merch:
        print(f"[*] {len(passage_merch)} magasin(s) visite(s) par le merch S{iso_week}, retire(s) des appels : "
              + ", ".join(r["magasin"] for r in passage_merch))
    due = [r for r in rows if r["_next"] and r["_next"] <= fri
           and id(r) not in handled and id(r) not in nrp_ids
           and r["pid"] not in merch_pids]
    # Les magasins PRIORITAIRES (cf. PRIORITE_PIDS) passent devant tout le reste.
    # Un PRIORITAIRE a toujours un creneau, meme tres en retard : sinon il tombe dans le
    # bloc win-back (sans jour) et plus il est oublie, moins il est appele (REGLES §24).
    anti = sorted([r for r in due if r["overdue_days"] <= DORMANT_THRESHOLD or r.get("priorite")],
                  key=lambda r: (0 if r.get("priorite") else 1,
                                 0 if r.get("suivi_impl") else 1,
                                 -r["overdue_days"], -int(r["avg_mois"])))
    winback = sorted([r for r in due if r["overdue_days"] > DORMANT_THRESHOLD and not r.get("priorite")],
                     key=lambda r: (0 if r.get("priorite") else 1,
                                    -r["overdue_days"], -int(r["avg_mois"])))
    urgences = charger_urgences(DATA / "televente_urgences.json")
    try:
        import json as _json
        dispo = _json.loads((DATA / "televente_dispo.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        dispo = {}
    urg_open = [u for u in urgences if u.get("statut") == "ouverte"]
    urg_done = [u for u in urgences if u.get("statut") != "ouverte"]
    urg_pids = {str(u["pid"]) for u in urg_open}
    anti = [r for r in anti if r["pid"] not in urg_pids]
    winback = [r for r in winback if r["pid"] not in urg_pids]
    for r in anti:
        r["_nrp_prev"] = r["_nrp"] is not None
    nb_impl = sum(1 for r in anti if r.get("suivi_impl"))
    relais = relais_merch(fri, merch_pids | urg_pids | {r['pid'] for r in rows})

    work_days = [(JOURS[i], mon + timedelta(days=i)) for i in range(5)]
    open_days = [(n, d) for n, d in work_days if d not in FERIES_BE]
    queue = list(anti) + relais  # relais apres les appels televente dus
    # Repartition : DAILY est un PLAFOND, pas une cible. Semaine creuse (file <
    # capacite) -> on lisse sur tous les jours ouvres au lieu de saturer le lundi
    # et de laisser jeudi/vendredi vides. L'ordre de priorite est conserve : les
    # plus en retard restent en tete de semaine.
    nd = len(open_days)
    per_day = min(DAILY, -(-len(queue) // nd)) if nd and queue else DAILY
    day_slots = []
    for n, d in work_days:
        if d in FERIES_BE:
            day_slots.append((n, d, [], True))
        else:
            chunk, queue = queue[:per_day], queue[per_day:]
            day_slots.append((n, d, chunk, False))
    overflow = queue

    P = [f"""<!DOCTYPE html>
<html lang="fr"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Planning Télévente — Teatower</title>
<style>{CSS}</style></head><body>
<h1>Planning Télévente — Teatower</h1>
<p class="subtitle">Télévendeuse : Vanessa &nbsp;|&nbsp; Semaine S{iso_week} ({mon.strftime('%d/%m')}–{fri.strftime('%d/%m')}) &nbsp;|&nbsp; ~{DAILY} appels/jour &nbsp;|&nbsp; généré le {stamp}</p>

<div class="tabs">
  <button class="tab-btn active" id="tab-planning" onclick="showTab('planning')">📞 Planning S{iso_week}</button>
  <button class="tab-btn" id="tab-contacts" onclick="showTab('contacts')">📇 Contacts ({len(rows)})</button>
</div>

<div class="view active" id="view-planning">
<div class="summary">
  <div class="summary-card" style="background:#d00000"><div class="num">{len(urg_open)}</div><div class="label">🚨 Urgences</div></div>
  <div class="summary-card"><div class="num">{len(anti)}</div><div class="label">À appeler</div></div>
  <div class="summary-card"><div class="num">{nb_impl}</div><div class="label">📍 Suivi implant.</div></div>
  <div class="summary-card" style="background:#1c7ed6"><div class="num">{len(relais)}</div><div class="label">🔁 Relais merch</div></div>
  <div class="summary-card"><div class="num">{len(commande_wk)}</div><div class="label">Commandé S{iso_week}</div></div>
  <div class="summary-card"><div class="num">{len(refus_wk)}</div><div class="label">Refus S{iso_week}</div></div>
  <div class="summary-card"><div class="num">{len(nrp_wk)}</div><div class="label">↪ Reportés S+1</div></div>
</div>

<div class="rules">
  <strong>Issues d'appel — à saisir dans la fiche Odoo du magasin :</strong><br>
  ✅ Commande → encoder la SO.&nbsp; ❌ Refus → <code>[APPEL {today} REFUS]</code>.&nbsp; ☎️ Injoignable → <code>[APPEL {today} NRP]</code>.<br>
  📍 <strong>Suivi implantation</strong> : quand le merch pose <code>[IMPL date]</code> sur la fiche, le magasin arrive ici en appel de suivi à <strong>J+15</strong> (au lieu de 28j) — Vanessa vérifie si réassort nécessaire.<br>
  🚨 <strong>Urgence</strong> : si le merch passe et que le <strong>responsable n'est pas là</strong> (message #merchandiser), le magasin arrive ici <strong>le jour ouvré suivant</strong>, en tête de journée (hors quota). Elle se clôture seule dès qu'une commande est encodée ou que l'appel est noté dans Odoo.<br>
  🔁 <strong>Relais merch</strong> : magasins MEDIUM / LOW visités moins souvent par Gilles (60 / 90 j). Vanessa appelle entre deux visites (MEDIUM à J+30, LOW à J+30 et J+60) : état du rayon + commande. Noter <code>[APPEL date ...]</code> dans Odoo comme d'habitude.<br>
  Segment : réfs ≤ 10 OU (dist &gt; 60 km ET réfs &lt; 20). Pas de mail/calendrier auto.
</div>
"""]
    if urg_open or urg_done:
        items = []
        for u in urg_open:
            j = date.fromisoformat(u["jour"])
            v = date.fromisoformat(u["visite"])
            items.append(f'<li><strong>{esc(u["magasin"])}</strong> #{u["pid"]} — à appeler le '
                         f'<strong>{JOURS_FR[j.weekday()]} {j.strftime("%d/%m")}</strong>'
                         + (' <span class="badge badge-retard">en retard</span>' if u.get("en_retard") else "")
                         + f' <span style="color:#666">(visite du {v.strftime("%d/%m")})</span></li>')
        for u in urg_done:
            items.append(f'<li style="color:#2b8a3e">✔️ {esc(u["magasin"])} — {esc(u["statut"])}</li>')
        P.append(f'<div class="urg-box"><h3>🚨 Urgences — responsable absent à la visite ({len(urg_open)})</h3>'
                 f'<ul>{"".join(items)}</ul></div>')
        hors = [u for u in urg_open if not (mon <= date.fromisoformat(u["jour"]) <= fri)]
        if hors:
            P.append('<h2 class="section-title">🚨 Urgences à traiter (hors semaine affichée)</h2>')
            for i, u in enumerate(sorted(hors, key=lambda u: u["jour"]), 1):
                P.append(render_urgence(u, i))

    dispo_wk = [(n, d, dispo[d.isoformat()]) for n, d in work_days if d.isoformat() in dispo]
    if dispo_wk:
        P.append('<div class="dispo-box"><strong>🕐 Disponibilités de Vanessa cette semaine</strong><ul>'
                 + "".join(f'<li><strong>{n} {d.strftime("%d/%m")}</strong> : {esc(h)}</li>' for n, d, h in dispo_wk)
                 + '</ul></div>')
    P.append(f'<h2 class="section-title">📞 Semaine S{iso_week} — {len(anti)} appels + {len(relais)} relais merch</h2>')
    if not anti:
        P.append('<div class="alert">Aucun magasin dû cette semaine 🎉 — piocher dans le win-back.</div>')
    for n, d, chunk, ferie in day_slots:
        if ferie:
            P.append(f'<div class="day"><div class="day-header day-ferie">{n} {d.strftime("%d/%m")} '
                     f'<span class="cnt">🚫 JOUR FÉRIÉ</span></div></div>')
            continue
        urg_j = [u for u in urg_open if u["jour"] == d.isoformat()]
        cnt = f"{len(chunk)} appels" + (f" + 🚨 {len(urg_j)} urgent" if urg_j else "")
        dsp = (f' <span class="dispo">🕐 {esc(dispo[d.isoformat()])}</span>' if d.isoformat() in dispo else "")
        P.append(f'<div class="day"><div class="day-header"><span>{n} {d.strftime("%d/%m")}{dsp}</span> <span class="cnt">{cnt}</span></div>')
        if not chunk and not urg_j:
            P.append('<div class="call" style="color:#888">— rien à appeler ce jour —</div>')
        for i, u in enumerate(urg_j, 1):
            P.append(render_urgence(u, i))
        for i, r in enumerate(chunk, len(urg_j) + 1):
            P.append(render_relais(r, i) if '_relais_due' in r else render_call(r, i))
        P.append('</div>')

    if overflow:
        P.append(f'<div class="alert"><strong>{len(overflow)} appels au-delà de la capacité S{iso_week}</strong> (report S+1) : '
                 + ", ".join(esc(r.get("magasin") or r.get("display_name") or r.get("store_name")) for r in overflow[:15]) + '.</div>')

    if nrp_wk:
        P.append(f'<h2 class="section-title">☎️ Injoignables — reportés S+1 ({len(nrp_wk)})</h2>')
        for r in sorted(nrp_wk, key=lambda r: -r["overdue_days"]):
            P.append(f'<div class="recap"><span class="badge badge-nrp">NRP {r["_nrp"]}</span> '
                     f'<strong>{esc(r["magasin"])}</strong> #{r["pid"]} — {r.get("contact_phone") or r["phone"] or "tél?"}</div>')

    if commande_wk or refus_wk:
        P.append(f'<h2 class="section-title">✔️ Réalisé cette semaine ({len(commande_wk)+len(refus_wk)})</h2>')
        for r in commande_wk:
            P.append(f'<div class="recap"><span class="badge badge-ok">commandé {r["_lo"]}</span> <strong>{esc(r["magasin"])}</strong> #{r["pid"]}</div>')
        for r in refus_wk:
            P.append(f'<div class="recap"><span class="badge badge-refus">refus {r["_refus"]}</span> <strong>{esc(r["magasin"])}</strong> #{r["pid"]} — recontact ~{r["target_interval"]}j</div>')

    if winback:
        P.append(f'<h2 class="section-title">🔄 Win-back — dormants &gt;90j ({len(winback)})</h2>')
        P.append('<div class="alert">Clients perdus de vue. Discours réactivation. À traiter quand la semaine est creuse.</div>')
        for i, r in enumerate(winback, 1):
            P.append(render_call(r, i))
    P.append('</div>')  # view-planning

    # vue contacts
    P.append('<div class="view" id="view-contacts">')
    P.append('<h2 class="section-title">📇 Contacts GMS — pool télévente</h2>')
    P.append(render_contacts(rows))
    P.append('</div>')

    P.append(f"<script>{JS}</script></body></html>")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(P), encoding="utf-8")
    cap = len(open_days) * DAILY
    print(f"[+] Page S{iso_week} : {OUT}")
    print(f"    Urgences ouvertes {len(urg_open)} | A appeler {len(anti)} (dont {nb_impl} suivi-impl, cap {cap}) | relais merch {len(relais)} | cmd {len(commande_wk)} | "
          f"refus {len(refus_wk)} | NRP {len(nrp_wk)} | winback {len(winback)} | overflow {len(overflow)}")


if __name__ == "__main__":
    main()
