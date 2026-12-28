"""
_forecast_s01_s02.py — planning merch S01 et S02 2027 (Nicolas 28/12/2026).
Réutilise le moteur de _forecast_s48_s52.py ; seuls changent le pool, les semaines,
la limite de retour (17:00 : Marvin a fini le 23/12) et les contraintes mises à jour.
Pas de boutique Teatower dans les tournées (sauf demande).
"""
import re, sys
from datetime import date, timedelta
import _forecast_s48_s52 as F

F.POOL = F.ROOT / "data" / "planning_pool_2026-12-28.csv"
F.TV = F.ROOT / "data" / "televente_pool_2026-12-28.csv"
F.WEEKS = [("s01", date(2027, 1, 4), F.M("17:00")), ("s02", date(2027, 1, 11), F.M("17:00"))]
F.FERIES = set()
JAMAIS = dict(days=set())
F.CONSTR.update({
    "TT_WATERLOO": JAMAIS,
    "2821": JAMAIS,    # ITM Belgrade : le nouveau gérant veut d'abord voir Jérôme (Vanessa 23/12)
    "5830": JAMAIS,    # Proxy Boitsfort : doublon de #3191, suivi par Vanessa
    "113498": JAMAIS,  # Materne : pas avant 30 j -> 16/01
    "7760": JAMAIS,    # Hyper Fléron : pas avant 30 j -> 21/01
    "6838": dict(days=F.ALL - {3}),                              # Ottignies : Mme Galletas absente le jeudi
    "5449": dict(win={0: (F.M("13:00"), F.M("23:00"))}),         # Sombreffe : ouvre à 13h le lundi
    "116869": dict(days=F.ALL - {4}),                            # Tilff : Christine absente le vendredi
    "3000": dict(days={1}, latest=F.M("11:35")),                 # ITM Jambes : mardi matin
    "123297": dict(days=F.ALL - {3}, latest=F.M("11:35")),       # Spar Gembloux : matin, pas le jeudi
    "122991": dict(days=F.ALL - {0}, latest=F.M("11:35")),       # Anthée : matin, jamais lundi
})
PAS_AVANT = {"6999": date(2027, 1, 11),   # Hyper Marche : David, à partir de la 2e semaine de janvier
             "8779": date(2027, 1, 11)}   # Le Beau Rivage : 30 j minimum
F.CONSTR["8779"] = dict(days={3})         # le jeudi si possible


def visites_s53():
    sys.path.insert(0, str(F.ROOT / "scripts"))
    import planning_data as P
    for i, d in enumerate(P.S53["days"]):
        for s in d["stops"]:
            m = re.search(r"#(\d+)\)", s["n"])
            if m: F.S47[m.group(1)] = date(2026, 12, 28) + timedelta(days=i)


F.load_s47 = visites_s53
# « pas avant » : jours interdits tant que la semaine construite commence avant la date
_win, _sem = F.window, {"mon": None}
F.window = lambda pid, wd: None if pid in PAS_AVANT and _sem["mon"] < PAS_AVANT[pid] else _win(pid, wd)


class _W(list):
    def __iter__(self):
        for w in list.__iter__(self):
            _sem["mon"] = w[1]
            yield w


F.WEEKS = _W(F.WEEKS)
if __name__ == "__main__":
    F.main()
