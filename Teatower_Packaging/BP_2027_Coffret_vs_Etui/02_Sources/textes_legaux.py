# -*- coding: utf-8 -*-
"""Textes legaux FR / NL / EN des 4 boites x20 (UE 1169/2011, UE 2018/848), memes regles que le BP etiquettes 2027.
Sources : fiches techniques du fournisseur (references dans la memoire / BP etiquettes, repo prive) ; etiquette actuelle pour le 631 (fiche a demander).
Q = pourcentage inconnu, surligne : a remplacer par la valeur du fournisseur avant impression. Pas de « peut contenir » : recettes sans fruits a coques, plan HACCP v1.1."""
import re
Q = '<mark>(… %)</mark>'
BIO = {"fr": "*Ingrédient issu de l'agriculture biologique.", "nl": "*Ingrediënt van biologische oorsprong.", "en": "*Organically grown ingredient."}
D = {
 "279": dict(bio=0, saveurs_nl="Aardbei, braam, zwarte bes, framboos", theine=("Sans théine", "Zonder theïne"), cote=[("Fraise", "Aardbei"), ("Mûre", "Braam"), ("Cassis", "Zwarte bes"), ("Framboise", "Framboos")],
  nom=("Infusion de fruits aromatisée", "Gearomatiseerde vruchteninfusie", "Flavoured fruit infusion"),
  ing=(f"hibiscus, cynorhodon, morceaux de pomme (pomme, antioxydant : acide citrique, sel, antioxydant : acide ascorbique), baies de sureau, feuilles de ronce (1 %), arôme, feuilles de ronce douce, mûres {Q}, morceaux de fraise (1 %), cassis {Q}, morceaux de framboise {Q}.",
       f"hibiscus, rozenbottel, appelstukjes (appel, antioxidant: citroenzuur, zout, antioxidant: ascorbinezuur), vlierbessen, braambladeren (1 %), aroma, zoete braambladeren, bramen {Q}, aardbeistukjes (1 %), zwarte bessen {Q}, frambozenstukjes {Q}.",
       f"hibiscus, rosehip, apple pieces (apple, antioxidant: citric acid, salt, antioxidant: ascorbic acid), elderberries, blackberry leaves (1%), flavouring, sweet blackberry leaves, blackberries {Q}, strawberry pieces (1%), blackcurrants {Q}, raspberry pieces {Q}."),
  prep=("100 °C", "5-10 min"), caf=0, nut=("13 kJ / 3 kcal", "< 0,1 g", "< 0,1 g", "0,7 g", "0,3 g", "0,1 g", "0,01 g")),
 "735": dict(bio=1, saveurs=("Goût pêche",), taille=13.6, saveurs_nl="Perziksmaak", theine=("Sans théine", "Zonder theïne"), dessins=["Rooibos vert", "Souci"], cote=[(None, "Goût pêche", "Perziksmaak"), ("Rooibos vert", "Groene rooibos"), ("Souci", "Goudsbloem")],
  nom=("Rooibos vert aromatisé bio", "Gearomatiseerde groene rooibos bio", "Organic flavoured green rooibos"),
  ing=(f"rooibos vert* (appellation d'origine protégée) {Q}, morceaux de pomme*, zestes de citron*, arôme naturel de pêche, soucis* {Q}, poivre rose*, arôme naturel de vanille.",
       f"groene rooibos* (beschermde oorsprongsbenaming) {Q}, appelstukjes*, citroenschil*, natuurlijk perzikaroma, goudsbloemen* {Q}, roze peper*, natuurlijk vanillearoma.",
       f"green rooibos* (protected designation of origin) {Q}, apple pieces*, lemon peel*, natural peach flavouring, marigold* {Q}, pink pepper*, natural vanilla flavouring."),
  prep=("100 °C", "5-10 min"), caf=0, nut=None),
 "631": dict(bio=0, saveurs_nl="Aardbei, roos & lavendel", theine=("Avec théine", "Met theïne"), cote=[("Fraise", "Aardbei"), ("Rose", "Roos"), ("Lavande", "Lavendel"), ("Thé vert", "Groene thee")],
  nom=("Thé vert aromatisé", "Gearomatiseerde groene thee", "Flavoured green tea"),
  ing=(f"thé vert de Chine (76 %), raisins secs (raisins, huile de tournesol), morceaux de fraise {Q}, boutons de rose {Q}, arôme, poivre rose, fleurs de lavande {Q}.",
       f"Chinese groene thee (76 %), rozijnen (druiven, zonnebloemolie), aardbeistukjes {Q}, rozenknoppen {Q}, aroma, roze peper, lavendelbloemen {Q}.",
       f"Chinese green tea (76%), raisins (grapes, sunflower oil), strawberry pieces {Q}, rose buds {Q}, flavouring, pink pepper, lavender flowers {Q}."),
  prep=("75 °C", "2-3 min"), caf=1, nut="neg"),
 "880": dict(bio=1, saveurs_nl="Bergamot & korenbloem", theine=("Avec théine", "Met theïne"), cote=[("Bergamote", "Bergamot"), ("Bleuet", "Korenbloem"), ("Thé noir", "Zwarte thee")],
  nom=("Thé noir aromatisé bio", "Gearomatiseerde zwarte thee bio", "Organic flavoured black tea"),
  ing=(f"thé noir* {Q}, huile de bergamote* {Q}, fleurs de bleuet* {Q}, arôme naturel de citron.", f"zwarte thee* {Q}, bergamotolie* {Q}, korenbloemen* {Q}, natuurlijk citroenaroma.", f"black tea* {Q}, bergamot oil* {Q}, cornflowers* {Q}, natural lemon flavouring."),
  prep=("90-95 °C", "3-5 min"), caf=1, nut=None)}
L = (("FR", "Ingrédients", "Préparation", "1 infusette pour 25 cl d'eau à {t}, laisser infuser {m}.", ("Naturellement sans théine.", "Contient de la théine."), "À conserver au sec, à l'abri de la lumière et des odeurs."),
     ("NL", "Ingrediënten", "Bereiding", "1 theebuiltje voor 25 cl water van {t}, {m} laten trekken.", ("Van nature theïnevrij.", "Bevat theïne."), "Droog, donker en geurvrij bewaren."),
     ("EN", "Ingredients", "Preparation", "1 tea bag for 25 cl of water at {t}, steep for {m}.", ("Naturally caffeine-free.", "Contains caffeine."), "Store in a dry, dark and odour-free place."))
NUT = ("Énergie / Energie / Energy", "Matières grasses / Vetten / Fat", "– dont acides gras saturés / waarvan verzadigde vetzuren / of which saturates", "Glucides / Koolhydraten / Carbohydrate", "– dont sucres / waarvan suikers / of which sugars", "Protéines / Eiwitten / Protein", "Sel / Zout / Salt")
CSS = """.lg{font-family:Poppins;font-size:2.3px;line-height:1.17;color:#1E1A18;font-weight:400}.lg *{margin:0;padding:0}.lg b{font-weight:600}.lg .n{white-space:nowrap}.lg .b{display:flex;gap:1.5px;margin-bottom:1.5px}
.lg .b>i{font-style:normal;flex:0 0 5px;height:3.5px;border-radius:.8px;font-size:2.3px;line-height:3.5px;font-weight:600;text-align:center;color:#fff}.lg h4{font-size:2.65px;font-weight:600;line-height:1.25}.lg mark{background:#FFE600;color:#000;padding:0 .2px}
.lg table{border-collapse:collapse;width:100%;margin:.2px 0 1.2px}.lg td{border-top:.12px solid #1E1A18;line-height:1.14;padding:.12px 0}.lg td+td{text-align:right;white-space:nowrap;padding-left:1px}.lg .k{display:flex;gap:2.5px;border-top:.25px solid #1E1A18;padding-top:1.2px}.lg .k>div{flex:1}"""
CSS = re.sub(r"(\d*\.?\d+)px", lambda m: f"{float(m[1])*20:g}px", CSS)   # compose a l'echelle 20 : Chrome arrondit les lignes au pixel
def dos(r, dark, w, h):
    """contenu HTML du panneau blanc du dos, w x h en mm"""
    d = D[r]; g = ""
    for j, (c, ti, tp, p, caf, cons) in enumerate(L):
        pc = p.format(t=f'<span class="n">{d["prep"][0]}</span>', m=f'<span class="n">{d["prep"][1]}</span>'); bio = " " + BIO[c.lower()] if d["bio"] else ""
        g += f'<div class="b"><i style="background:{dark}">{c}</i><div><h4>{d["nom"][j]}</h4><p><b>{ti}{" :" if c == "FR" else ":"}</b> {d["ing"][j]}{bio}</p><p><b>{tp}{" :" if c == "FR" else ":"}</b> {pc} {caf[d["caf"]]} {cons}</p></div></div>'
    if d["nut"] == "neg":
        g += '<p style="margin-bottom:30px"><b>Nutrition / Voedingswaarde:</b> 100 ml d\'infusion préparée contiennent des quantités négligeables d\'énergie, de matières grasses, d\'acides gras saturés, de glucides, de sucres, de protéines et de sel. / 100 ml bereide thee bevat te verwaarlozen hoeveelheden energie, vetten, verzadigde vetzuren, koolhydraten, suikers, eiwitten en zout. / 100 ml of prepared tea contains negligible amounts of energy, fat, saturates, carbohydrate, sugars, protein and salt.</p>'
    elif d["nut"]:
        # en ligne : le tableau (36 mm) ne tient pas au dos de cette recette, art. 34.2
        g += '<p style="margin-bottom:24px"><b>Valeurs nutritionnelles / Voedingswaarden / Nutrition values, 100 ml d\'infusion préparée / bereide infusie / prepared:</b> ' + "; ".join(f'{a.lstrip("– ")} <span class="n">{b.replace("<", "&lt;")}</span>' for a, b in zip(NUT, d["nut"])) + '.</p>'
    q = '<b class="n">20 × 2 g = 40 g ℮</b>'; ddm = 'À consommer de préférence avant fin / Ten minste houdbaar tot einde / Best before end: <mark>MM/AAAA</mark>'; lot = 'Lot / Partij / Batch: <mark>L000000</mark>'
    adr = '<p><b>Teatower SA</b>, rue Saint-Paul 7, 4000 Liège, Belgique / België</p><p>teatower.com</p><p>Boîte : papier-carton / Doos: papier-karton / Box: paper &amp; card</p>'
    bas = ""
    if d["bio"]: g += f'<div class="k"><div><p>{q}</p><p>{ddm}</p><p>{lot}</p></div><div>{adr}</div></div>'
    else:         # pas d'eurofeuille : l'adresse se loge a gauche du code-barres
        g += f'<div class="k"><div><p>{ddm}</p></div></div>'
        bas = f'<foreignObject x="0" y="{(h+.6)*20}" width="680" height="480"><div xmlns="http://www.w3.org/1999/xhtml" class="lg"><p>{lot}</p><p>{q}</p>{adr}</div></foreignObject>'
    return f'<g transform="scale(.05)"><foreignObject x="0" y="0" width="{w*20}" height="{h*20}"><div xmlns="http://www.w3.org/1999/xhtml" class="lg" id="lg{r}" data-h="{h*20}">{g}</div></foreignObject>{bas}</g>'
