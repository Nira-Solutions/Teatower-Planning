# -*- coding: utf-8 -*-
"""V11 (24/12/2026, demande de Nicolas) : dos complet FR / NL / EN / DE / ES, code-barres sous la boite + mentions UE 1169/2011, 2011/91, 2018/775, 2018/848 et plan HACCP §8.
Reprend textes_legaux.py (FR, NL, EN) et ajoute l'allemand et l'espagnol. Surligne jaune = donnee attendue, a remplacer avant impression.
Texte 2,3 mm Roboto Condensed = hauteur d'x 1,21 mm (minimum legal 1,2 mm). Coordonnees en mm dans le dos 95 x 158, encoche du pouce a gauche (centre v = 79)."""
import re, textes_legaux as TL
Q = TL.Q; A = lambda t: f"<mark>{t}</mark>"
DE = {
 "279": ("Aromatisierter Früchtetee", f"Hibiskus, Hagebutten, Apfelstücke (Apfel, Antioxidationsmittel: Citronensäure, Salz, Antioxidationsmittel: Ascorbinsäure), Holunderbeeren, Brombeerblätter (1 %), Aroma, süße Brombeerblätter, Brombeeren {Q}, Erdbeerstücke (1 %), schwarze Johannisbeeren {Q}, Himbeerstücke {Q}."),
 "735": ("Aromatisierter grüner Rooibos, bio", f"grüner Rooibos* (geschützte Ursprungsbezeichnung) {Q}, Apfelstücke*, Zitronenschalen*, natürliches Pfirsicharoma, Ringelblumenblüten* {Q}, rosa Pfeffer*, natürliches Vanillearoma."),
 "631": ("Aromatisierter grüner Tee", f"grüner Tee aus China (76 %), Rosinen (Trauben, Sonnenblumenöl), Erdbeerstücke {Q}, Rosenknospen {Q}, Aroma, rosa Pfeffer, Lavendelblüten {Q}."),
 "880": ("Aromatisierter schwarzer Tee, bio", f"schwarzer Tee* {Q}, Bergamotteöl* {Q}, Kornblumenblüten* {Q}, natürliches Zitronenaroma.")}
ES = {
 "279": ("Infusión de frutas aromatizada", f"hibisco, escaramujo, trozos de manzana (manzana, antioxidante: ácido cítrico, sal, antioxidante: ácido ascórbico), bayas de saúco, hojas de zarza (1 %), aroma, hojas de zarza dulce, moras {Q}, trozos de fresa (1 %), grosellas negras {Q}, trozos de frambuesa {Q}."),
 "735": ("Rooibos verde aromatizado ecológico", f"rooibos verde* (denominación de origen protegida) {Q}, trozos de manzana*, cáscara de limón*, aroma natural de melocotón, caléndula* {Q}, pimienta rosa*, aroma natural de vainilla."),
 "631": ("Té verde aromatizado", f"té verde de China (76 %), pasas (uvas, aceite de girasol), trozos de fresa {Q}, capullos de rosa {Q}, aroma, pimienta rosa, flores de lavanda {Q}."),
 "880": ("Té negro aromatizado ecológico", f"té negro* {Q}, aceite de bergamota* {Q}, flores de aciano* {Q}, aroma natural de limón.")}
L = TL.L + (("DE", "Zutaten", "Zubereitung", "1 Teebeutel auf 25 cl Wasser ({t}), {m} ziehen lassen.", ("Von Natur aus koffeinfrei.", "Enthält Koffein."), "Trocken, licht- und geruchsgeschützt lagern."),
     ("ES", "Ingredientes", "Preparación", "1 bolsita por 25 cl de agua a {t}, dejar infusionar {m}.", ("Naturalmente sin teína.", "Contiene teína."), "Conservar en lugar seco, protegido de la luz y los olores."))
BIO = dict(TL.BIO, de="*Zutat aus ökologischer Landwirtschaft.", es="*Ingrediente procedente de la agricultura ecológica.")
ORI = {"279": "Hibiscus / Hibiskus / Hibisco: " + A("origine"), "735": "Rooibos: Afrique du Sud / Zuid-Afrika / South Africa / Südafrika / Sudáfrica", "631": "", "880": "Thé / Thee / Tea / Tee / Té: " + A("origine")}
NUT = [a + b for a, b in zip(TL.NUT, (" / Energie / Valor energético", " / Fett / Grasas", " / davon gesättigte Fettsäuren / de las cuales saturadas", " / Kohlenhydrate / Hidratos de carbono", " / davon Zucker / de los cuales azúcares", " / Eiweiß / Proteínas", " / Salz / Sal"))]
NEG = ("Infusion préparée : quantités négligeables d'énergie, de matières grasses, d'acides gras saturés, de glucides, de sucres, de protéines et de sel.",
       "Bereide thee: te verwaarlozen hoeveelheden energie, vetten, verzadigde vetzuren, koolhydraten, suikers, eiwitten en zout.",
       "Prepared tea: negligible amounts of energy, fat, saturates, carbohydrate, sugars, protein and salt.",
       "Zubereiteter Tee: vernachlässigbare Mengen an Energie, Fett, gesättigten Fettsäuren, Kohlenhydraten, Zucker, Eiweiß und Salz.",
       "Infusión preparada: cantidades insignificantes de valor energético, grasas, ácidos grasos saturados, hidratos de carbono, azúcares, proteínas y sal.")
X, Y, W, HT = 6.2, 13.2, 82.6, 117.6          # bloc de texte
YB = 131.4
ZONE = (53, 147.2, 36, 8.4)                   # DDM + lot : blanc, sans vernis
CSS = "".join(re.sub(r"(-?\d*\.?\d+)mm", lambda m: f"{float(m[1])*20:g}px", """
.l4{font-family:RobC;font-size:2.3mm;line-height:1.1;color:#1E1A18;font-weight:400}.l4 *{margin:0;padding:0}.l4 b{font-weight:700}.l4 .n{white-space:nowrap}
.l4 .s0{float:left;width:0;height:47.8mm}.l4 .s1{float:left;clear:left;width:11.6mm;height:33.2mm;shape-outside:circle(18mm at -6.2mm 18mm)}
.l4 .b{margin-bottom:.65mm}.l4 h4{font-family:Poppins;font-size:2.65mm;font-weight:600;line-height:1.2}.l4 h4 i{font-style:normal;display:inline-block;width:5mm;border-radius:.7mm;font-size:2.3mm;line-height:2.9mm;text-align:center;color:#fff;margin-right:1.2mm}
.l4 mark{background:#FFE600;color:#000}.l4 table{border-collapse:collapse;width:100%}.l4 td{border-top:.12mm solid #1E1A18;line-height:1.1;vertical-align:top}.l4 td+td{text-align:right;white-space:nowrap;padding-left:1mm}
.l4 .f{border-top:.25mm solid #1E1A18;padding-top:.6mm;margin-top:.6mm}""").splitlines()) + "".join(f"@font-face{{font-family:RobC;font-weight:{w};src:url(robotocond{w}.ttf)}}" for w in (400, 700))
def bloc(x, y, w, h, html, k=""):
    return f'<g transform="translate({x} {y}) scale(.05)"><foreignObject width="{w*20:g}" height="{h*20:g}"><div xmlns="http://www.w3.org/1999/xhtml"><div class="l4 {k}" data-h="{h*20:g}" style="display:flow-root">{html}</div></div></foreignObject></g>'
def dos(r, dark, base, bb, bi, trace_mot, T, nom, sav, eurofeuille):
    d = TL.D[r]; g = '<div class="s0"></div><div class="s1"></div>'; noms = d["nom"] + (DE[r][0], ES[r][0]); ings = d["ing"] + (DE[r][1], ES[r][1])
    for j, (c, ti, tp, p, caf, cons) in enumerate(L):
        s = " :" if c == "FR" else ":"; pc = p.format(t=f'<span class="n">{d["prep"][0]}</span>', m=f'<span class="n">{d["prep"][1]}</span>')
        g += f'<div class="b"><h4><i style="background:{dark}">{c}</i>{noms[j]}</h4><p><b>{ti}{s}</b> {ings[j]}{" " + BIO[c.lower()] if d["bio"] else ""} <b>{tp}{s}</b> {pc} {caf[d["caf"]]} {cons}</p></div>'
    if isinstance(d["nut"], tuple):
        g += '<div><p><b>Valeurs nutritionnelles / Voedingswaarden / Nutrition / Nährwerte / Información nutricional:</b> 100 ml d\'infusion préparée / bereide infusie / prepared infusion / zubereiteter Tee / infusión preparada. ' + "; ".join(f'{a.lstrip("– ")} <b class="n">{b.replace("<", "&lt;")}</b>' for a, b in zip(NUT, d["nut"])) + '.</p></div>'   # en ligne : le tableau ne tient pas (art. 34.2)
    else:
        g += '<div class="b"><p><b>Nutrition / Voedingswaarde / Nährwerte / Información nutricional</b> ' + A("à confirmer") + "<b>:</b> " + " / ".join(NEG) + '</p></div>'
    net = '<p style="font-size:62px;line-height:1.1"><b class="n">20 × 2 g = 40 g <span style="font-size:88px;line-height:.7">℮</span></b></p>'
    ori = f'<p>{ORI[r]}</p>' if ORI[r] else ""
    adr = '<p><b>Teatower SA</b>, rue Saint-Paul 7, 4000 Liège, Belgique / België / Belgium / Belgien / Bélgica</p>'
    pap = '<p>Boîte / Doos / Box / Schachtel / Caja: PAP 21</p>'; cond = '<p>Conditionné en Belgique / Verpakt in België / Packed in Belgium / Verpackt in Belgien / Envasado en Bélgica</p>'
    ddm = '<p><b>À consommer de préférence avant fin / Ten minste houdbaar tot einde / Best before end / Mindestens haltbar bis Ende / Consumir preferentemente antes del fin de:</b></p><p><b>Lot / Partij / Batch / Los / Lote:</b></p>'
    if d["bio"]:
        g += f'<div class="f">{adr}{cond}{ori}</div>'
        bas = f'<svg x="{X}" y="{YB}" width="18" height="12.06" viewBox="0 0 400 268">{eurofeuille}</svg>' + bloc(X + 20, YB - .3, 25, 12.6, net + pap + "<p>teatower.com</p>") + bloc(X, YB + 12.6, 45, 11.6, '<p><b>BE-BIO-01</b></p><p>Agriculture UE/non UE · EU-/niet-EU-landbouw</p><p>EU/non-EU Agriculture · Agricultura UE/no UE</p><p>EU-/Nicht-EU-Landwirtschaft</p>')
    else: bas = bloc(X, YB, 45, 24.2, net + adr + "<p>teatower.com</p>" + cond + ori + pap)
    zx, zy, zw, zh = ZONE
    return (f'<rect width="95" height="158" fill="{base}"/><rect x="-1" y="-1" width="97" height="12.4" fill="{bb}"/>' + trace_mot + T(91, 5.6, 3.8, nom, "Playfair Display", dark, 700, "end") + T(91, 9.3, 2.5, sav, "Poppins", dark, 600, "end")
        + f'<path d="M6,12.2 H89 a2,2 0 0 1 2,2 V154.4 a2,2 0 0 1 -2,2 H6 a2,2 0 0 1 -2,-2 V94.02 A15.55,15.55 0 0 0 4,63.98 V14.2 a2,2 0 0 1 2,-2Z" fill="#FFFFFF"/>'
        + bloc(X, Y, W, HT, g, "corps") + bloc(zx, YB, zw, zy - YB - .3, ddm) + f'<rect x="{zx}" y="{zy}" width="{zw}" height="{zh}" fill="#fff" stroke="#1E1A18" stroke-width=".15"/>' + bas)
# numeros libres dans Odoo au 24/12/2026 (suite de 5413393004350) ; a enregistrer chez GS1 et dans Odoo avant impression
EAN = {"279": "5413393004367", "735": "5413393004374", "631": "5413393004381", "880": "5413393004398"}
def dessous(r, ean):
    """code-barres sur le panneau du dessous (planche : x 432.5-524, y 379.5-475), environ 110 %"""
    return ean(458, 413, 42, 28, EAN[r])
