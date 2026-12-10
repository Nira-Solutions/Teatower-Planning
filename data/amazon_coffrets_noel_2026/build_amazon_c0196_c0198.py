"""Fichier Amazon (expedition par Teatower = FBM, fulfillment_channel DEFAULT) (meme modele que data/Teatower_Amazon_FBA_Ready.xlsx, mai 2026) pour C0196, C0197, C0198.
Ligne modele = C0184 (calendrier de l'avent, Gift Set). Photos = CDN Shopify (liens publics).
Usage : python build_amazon_c0196_c0198.py <dossier openpyxl>"""
import sys, os, csv, copy
sys.path.insert(0, sys.argv[1])
import openpyxl
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "Teatower_Amazon_FBA_Ready.xlsx")
OUT = os.path.join(HERE, "Teatower_Amazon_Coffrets_Noel_2026.xlsx")
TXT = os.path.join(HERE, "Teatower_Amazon_Coffrets_Noel_2026.txt")
BRAND = "TEATOWER, MARQUE BELGE - Créateur de thés et d'infusions depuis Liège. Coffret prêt à offrir, idéal sous le sapin, en cadeau d'entreprise ou pour un calendrier de Noël maison"
P = {
 "C0196": dict(qty=2900,
  ean="5413393004060", price="10.00", n=10, rec=5, img=["https://cdn.shopify.com/s/files/1/0761/7586/8243/files/coffret-cacahuete-2026-10-infusettes-teatower.png?v=1791702223"],
  title="Teatower Coffret Cacahuète 2026 - 10 Infusettes, 5 Thés et Infusions - Petit Cadeau de Noël",
  flavor="Assortiment 5 recettes (fruits, thé vert, thé noir, plantes, épices)",
  recettes=["La nana de Wépion (infusion de fruits : fraise, ananas, cerise, papaye)", "Le thé des amoureux (thé vert : fraise, rose, lavande)", "Délice de Montélimar (thé noir : amande, miel, nougat)", "Sérénité BIO (infusion de plantes : menthe, rose, lavande)", "Masala Chai (infusion épicée)"],
  per=2, allerg="Contient : amandes (fruits à coque), œuf (nougat de la recette Délice de Montélimar).",
  dims=(9, 9, 9), w=0.06, pw=0.10, est=False,
  intro="Le Coffret Cacahuète 2026 : un petit coffret de Noël de 10 infusettes, cinq recettes Teatower à deux infusettes chacune, pour goûter large sans se ruiner.",
  outro="Un petit cadeau facile à glisser sous le sapin, pour tous les budgets.",
  kw="coffret thé cadeau noël infusion assortiment infusettes petit cadeau collègue secret santa calendrier dégustation thé vert thé noir tisane belge"),
 "C0197": dict(qty=1180,
  ean="5413393004077", price="15.00", n=25, rec=5, img=["https://cdn.shopify.com/s/files/1/0761/7586/8243/files/coffret-decouverte-de-noel-2026-teatower.png?v=1791702230"],
  title="Teatower Coffret Découverte de Noël 2026 - 25 Infusettes, 5 Recettes Festives - Coffret Cadeau Thé et Infusion",
  flavor="Assortiment 5 recettes de Noël (pomme cannelle, chocolat noisette, orange cannelle, amande)",
  recettes=["Au coin du feu BIO (infusion de fruits : pomme, cerise, cannelle)", "Trésor des lutins BIO (infusion de fruits : chocolat, noisette)", "Récolte enchantée (infusion de fruits : orange, cannelle)", "Gourmandise de Noël (rooibos : amande)", "Matin enneigé (thé noir : amande, pomme, cannelle)"],
  per=5, allerg="Contient : amandes (fruits à coque).",
  dims=(20, 12, 7), w=0.06, pw=0.20, est=True,
  intro="Le Coffret découverte de Noël 2026 réunit 25 infusettes : cinq créations festives Teatower, cinq infusettes de chacune, pour faire de chaque jour de décembre un petit rituel gourmand.",
  outro="Un cadeau facile à offrir, et encore plus facile à adorer.",
  kw="coffret thé noël cadeau infusion festive 25 infusettes assortiment rooibos thé noir cannelle chocolat amande calendrier de l'avent tisane belge"),
 "C0198": dict(qty=300,
  ean="5413393004084", price="30.00", n=48, rec=12, img=["https://cdn.shopify.com/s/files/1/0761/7586/8243/files/coffret-noel-2026-c0198-boite-metal.png?v=1795700573"],
  title="Teatower Coffret Noël 2026 Boîte Métal - 48 Infusettes, 12 Thés et Infusions - Coffret Cadeau Premium",
  flavor="Assortiment 12 recettes de thés, rooibos et infusions",
  recettes=["Namasté BIO (plantes : verveine, orange, citron)", "Pomme vanille (fruits : pomme, citron, vanille)", "Marrakech Sunset BIO (thé vert : menthe, fleur d'oranger)", "Matin enneigé (thé noir : amande, pomme, cannelle)", "Récolte enchantée (fruits : orange, cannelle)", "Jardin de Babylone (rooibos : cassis, fraise, sureau)", "Le thé des amoureux (thé vert : fraise, rose, lavande)", "Trésor des lutins (fruits : chocolat, noisette)", "Spéculoos & Cie (thé noir : cardamome, amandes, cannelle)", "Au coin du feu (fruits : pomme, cerise, cannelle)", "Caramel beurre salé (thé noir : caramel beurre salé)", "Gourmandise de Noël (rooibos : amande)"],
  per=4, allerg="Contient : amandes (fruits à coque), lait (caramel de la recette Caramel beurre salé).",
  dims=(22, 16, 8), w=0.12, pw=0.45, est=True,
  intro="Le Coffret Noël 2026 en boîte métal réunit 48 infusettes : douze parfums enchantés, quatre infusettes de chacun, pour faire de chaque jour de décembre un petit rituel gourmand.",
  outro="Une boîte à offrir, ou à garder pour soi : la boîte métal se réutilise ensuite pour ranger thés et infusions.",
  kw="coffret thé noël boîte métal cadeau premium 48 infusettes 12 parfums assortiment thé vert thé noir rooibos infusion tisane belge cadeau entreprise"),
}
wb = openpyxl.load_workbook(SRC)
ws = wb["Amazon FBA - FR"]
H = [c.value for c in ws[1]]; col = {h: i for i, h in enumerate(H)}
tpl = None
for r in ws.iter_rows(min_row=3, values_only=True):
    if r[col["item_sku"]] == "C0184": tpl = list(r); break
assert tpl, "ligne modele C0184 introuvable"
for nm in list(wb.sheetnames):
    if nm != "Amazon FBA - FR": del wb[nm]
ws.delete_rows(3, ws.max_row)
rows = []
for sku, d in P.items():
    r = copy.copy(tpl); s = lambda k, v: r.__setitem__(col[k], v)
    rec_txt = " ; ".join(f"{d['per']} × {x}" for x in d["recettes"])
    s("item_sku", sku); s("external_product_id", d["ean"]); s("external_product_id_type", "EAN")
    s("item_name", d["title"]); s("brand_name", "Teatower"); s("manufacturer", "Teatower SA")
    s("bullet_point1", f"COFFRET CADEAU DE NOËL - {d['n']} infusettes, {d['rec']} recettes Teatower à {d['per']} infusettes chacune, pour goûter large et faire plaisir")
    s("bullet_point2", f"{d['rec']} RECETTES - " + " ; ".join(d["recettes"])[:480])
    s("bullet_point3", "PRÉPARATION SIMPLE - Une infusette par tasse de 20 à 25 cl. Thés verts 75-80 °C, 2-3 min ; thés noirs et rooibos 95 °C, 3-5 min ; infusions 100 °C, 5-7 min")
    s("bullet_point4", f"PRÊT À OFFRIR - Infusettes sous enveloppe individuelle pour garder les arômes. {d['allerg']}")
    s("bullet_point5", BRAND)
    s("product_description", f"{d['intro']} Contenu : {rec_txt}. {d['outro']} {d['allerg']} Conserver au sec, à l'abri de la lumière et des odeurs.")
    s("generic_keywords", d["kw"][:249])
    s("recommended_browse_nodes", "344155031")
    imgs = d["img"] + [None] * 5
    s("main_image_url", imgs[0]); s("other_image_url1", imgs[1]); s("other_image_url2", imgs[2]); s("other_image_url3", imgs[3]); s("other_image_url4", imgs[4])
    s("parent_child", None); s("parent_sku", None); s("relationship_type", None); s("variation_theme", None)
    s("standard_price", d["price"]); s("currency", "EUR"); s("quantity", d["qty"]); s("fulfillment_channel", "DEFAULT")  # FBM : Teatower expedie (offres Odoo is_fbm), stock = Odoo TT au 10/12
    s("condition_type", "New"); s("merchant_shipping_group_name", "Migrated Template")
    s("item_form", "Gift Set"); s("tea_type", "Tea"); s("flavor_name", d["flavor"]); s("caffeine_content", "Caffeinated")
    s("ingredients", f"Assortiment de {d['rec']} recettes : {rec_txt}. Liste détaillée des ingrédients de chaque recette sur l'emballage.")
    s("allergen_information", d["allerg"]); s("organic_certification", None); s("country_of_origin", "BE")
    s("storage_instructions", "Conserver au frais et au sec, à l'abri de la lumière")
    s("item_weight", d["w"]); s("item_weight_unit_of_measure", "KG")
    s("item_length", d["dims"][0]); s("item_width", d["dims"][1]); s("item_height", d["dims"][2]); s("item_dimensions_unit_of_measure", "CM")
    s("package_weight", d["pw"]); s("package_weight_unit_of_measure", "KG")
    s("number_of_items", 1); s("unit_count", d["n"]); s("unit_count_type", "Count"); s("product_tax_code", "A_GEN_TAX")
    s("is_expiration_dated_product", "TRUE"); s("shelf_life", "730"); s("prep_instructions", None)
    s("STATUS", "OK - DIMENSIONS ET POIDS ESTIMÉS, À MESURER" if d["est"] else "OK - POIDS ESTIMÉ, À PESER")
    s("packaging_material", "Boîte métal réutilisable, infusettes sous enveloppe individuelle" if sku == "C0198" else "Boîte carton, infusettes sous enveloppe individuelle")
    s("packaging_dimensions_raw", f"{d['dims'][0]*10} x {d['dims'][1]*10} x {d['dims'][2]*10} mm")
    s("tea_bag_material", "Sugarcane starch, certified non-GMO, 100% compostable")
    ws.append(r); rows.append(r)
wb.save(OUT)
with open(TXT, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\r\n")
    for rr in [H, [c.value for c in ws[2]]] + rows:
        w.writerow(["" if v is None else str(v).replace("\t", " ").replace("\n", " ") for v in rr])
print("ok", OUT)
