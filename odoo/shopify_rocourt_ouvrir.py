# -*- coding: utf-8 -*-
"""Ouvre le retrait en magasin de Rocourt (28/12/2026). Meme ordre que Liege/Namur :
  creer   : location Shopify (fermee au web) + mapping shopify_ept -> entrepot ROC #9
  (puis odoo/shopify_export_stock_complet.py --drain N)
  stock   : lecture seule, Shopify vs Odoo pour Rocourt et le temoin Waterloo
  odoo    : notification magasin (parametre e-mail + entrepot 9 dans base.automation #1)
  ouvrir  : fulfillsOnlineOrders + retrait natif, puis controle des profils d'expedition
Le jeton du connecteur est lu dans Odoo a chaque execution, jamais ecrit (depot public). Idempotent."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shopify_pickup_activer as A
from shopify_export_stock_complet import connect
call = connect(); gql = A.gql_factory(A.jeton_connecteur())
NOM, WH = "Rocourt", 9
def loc():
    return next((n for n in A.etat(gql).values() if n["name"] == NOM), None)
def creer():
    l = loc()
    if not l:
        r = gql("""mutation($i:LocationAddInput!){locationAdd(input:$i){location{legacyResourceId name fulfillsOnlineOrders} userErrors{field message}}}""",
                {"i": {"name": NOM, "fulfillsOnlineOrders": False, "address": {"address1": "Chaussée de Tongres 269", "address2": "Shopping Cora Rocourt",
                       "zip": "4000", "city": "Liège", "countryCode": "BE"}}})["locationAdd"]
        if r["userErrors"]: raise SystemExit(r["userErrors"])
        l = r["location"]
    lid = str(l["legacyResourceId"]); print("location Shopify", lid)
    ids = call("shopify.location.ept", "search", [[["shopify_location_id", "=", lid]]])
    v = {"name": NOM, "instance_id": 1, "shopify_location_id": lid, "export_stock_warehouse_ids": [(6, 0, [WH])],
         "import_stock_warehouse_id": WH, "warehouse_for_order": WH}
    if ids: call("shopify.location.ept", "write", [ids, v])
    else: ids = [call("shopify.location.ept", "create", [v])]
    print(call("shopify.location.ept", "read", [ids], {"fields": ["name", "shopify_location_id", "export_stock_warehouse_ids", "warehouse_for_order"]}))
def stock():
    cibles = {str(loc()["legacyResourceId"]): (NOM, 4712), "108808798547": ("Waterloo", 4532)}
    shop = {k: {} for k in cibles}
    for lid in cibles:
        cur = None
        while True:
            d = gql("""query($id:ID!,$c:String){location(id:$id){inventoryLevels(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{quantities(names:["available"]){quantity} item{sku}}}}}""",
                    {"id": "gid://shopify/Location/" + lid, "c": cur})["location"]["inventoryLevels"]
            for n in d["nodes"]:
                if n["item"]["sku"]: shop[lid][n["item"]["sku"]] = n["quantities"][0]["quantity"]
            if not d["pageInfo"]["hasNextPage"]: break
            cur = d["pageInfo"]["endCursor"]
    for lid, (nom, sl) in cibles.items():
        prods = call("product.product", "search_read", [[["default_code", "in", list(shop[lid]) or ["-"]]]], {"fields": ["default_code", "free_qty"], "context": {"location": sl}})
        odoo = {p["default_code"]: p["free_qty"] for p in prods if not p["default_code"].startswith(("VR", "CHEQUE"))}
        ko = [(s, shop[lid][s], q) for s, q in odoo.items() if max(0, int(q)) != max(0, shop[lid][s])]
        print("%s : %d refs sur Shopify, %d comparees, %d ecarts (%.1f %% OK), %d en stock" % (nom, len(shop[lid]), len(odoo), len(ko), 100 - 100.0 * len(ko) / max(1, len(odoo)), sum(q > 0 for q in shop[lid].values())), ko[:15])
def odoo():
    k = "teatower.retrait.email.ROC"
    if not call("ir.config_parameter", "search", [[["key", "=", k]]]):
        call("ir.config_parameter", "create", [{"key": k, "value": "magasinrocourt@teatower.com"}])
    d = call("base.automation", "read", [[1]], {"fields": ["filter_domain"]})[0]["filter_domain"]
    if "[3,4,5]" in d: call("base.automation", "write", [[1], {"filter_domain": d.replace("[3,4,5]", "[3,4,5,9]")}])
    print(call("base.automation", "read", [[1]], {"fields": ["filter_domain", "active"]}))
def ouvrir():
    gid = "gid://shopify/Location/" + str(loc()["legacyResourceId"])
    print(gql(A.M_FULFILLS, {"id": gid, "input": {"fulfillsOnlineOrders": True}}))
    print(gql(A.M_PICKUP, {"input": {"locationId": gid, "pickupTime": A.DELAI, "instructions": A.INSTRUCTIONS}}))
    A.affiche(A.etat(gql), "ETAT APRES"); A.controle_tarifs(gql)
    print(gql("{deliveryProfiles(first:10){nodes{name profileLocationGroups{locationGroup{locations(first:20){nodes{name}}}}}}}"))
{"creer": creer, "stock": stock, "odoo": odoo, "ouvrir": ouvrir}[sys.argv[1]]()
