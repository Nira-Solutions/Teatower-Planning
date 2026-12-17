"""gms_match.py — reconnaissance UNIQUE des magasins GMS (merch ET televente). REGLES §24.

Pourquoi : jusqu'au 17/12/2026 chaque script avait sa liste de libelles (« Carrefour
Market », « Carrefour Hyper »...) et l'un distinguait les majuscules, l'autre pas.
« UNIC S.A. Carrefour Florenville », « Intermaché Anhée » (faute de frappe) ou
« INTERMARCHÉ DE HERVE » n'etaient donc dans AUCUNE liste, sans la moindre alerte.

Ici on cherche l'ENSEIGNE, sans casse ni accents, quel que soit le reste du nom.
"""
import re
import unicodedata

GMS_PARENT_NAMES = ("delhaize le lion", "carrefour belgium")
ENSEIGNE_RE = re.compile(
    r"\bcarrefour\b|\bdelhaize\b|\binterm\w*ch\w*|\bitm\b|\bspar\b|\bad\b|\baffilie\b|\blouis delhaize\b")

# Le nom contient une enseigne mais ce n'est PAS un magasin GMS.
PAS_GMS_PIDS = {
    2903, 122013,  # DEDROP - Brasserie le Carrefour (Horeca)
}
# Magasins GMS sans enseigne reconnaissable dans le nom.
GMS_PIDS = {
    126586,  # Proxy Idalie (Ixelles)
}

# Fiches en double / contacts de livraison -> fiche magasin de reference. Les
# commandes passees sur l'une comptent pour l'autre : pas de double passage, et
# la derniere commande est la bonne.
ALIAS_PIDS = {
    7092: 9046,    # Hypermarkt Carrefour JAMBES -> Carrefour Hyper de Jambes
    6839: 6999,    # Hypermarche Carrefour MARCHE -> Carrefour Hyper Marche-en-Famenne
    7431: 60001,   # Hyper carrefour Boncelles -> Carrefour Hyper Boncelles
    7035: 8159,    # Nathalie Stichelbaut (Delhaize Marche #7034) -> Delhaize de Marche
    7034: 8159,
    5647: 2924,    # Jerome Debus -> Delhaize Incourt
    7004: 7003,    # Caroline Leidgens -> Intermarche Heusy
    6098: 3272,    # adresse de livraison -> UNIC S.A. Carrefour Florenville
    7430: 8488,    # Hyper Carrefour Drogenbos (doublon)
    7873: 8169,    # Delhaize bois de breux (meme telephone) -> Delhaize Bois-de-breux
}


def canon(pid):
    return ALIAS_PIDS.get(pid, pid)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).casefold()


def is_gms(name, parent_name="", pid=None):
    if pid in PAS_GMS_PIDS:
        return False
    if pid in GMS_PIDS:
        return True
    parent = norm(parent_name)
    if any(c in parent for c in GMS_PARENT_NAMES):
        return True
    return bool(ENSEIGNE_RE.search(norm(name)))
