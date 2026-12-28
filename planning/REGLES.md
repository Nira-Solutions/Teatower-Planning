# Règles de planification merchandiser — Teatower

> Règles durables à **relire systématiquement** avant toute génération de planning ou tournée.

---

## 0. Source maître Odoo — script `build_planning_pool.py` (REGLE DURE)

**Toute génération de queue ou de planning hebdomadaire DOIT commencer par l'exécution du script :**

```bash
python C:\Users\FlowUP\OneDrive\Teatower-Planning\scripts\build_planning_pool.py
```

Le script dérive en temps réel depuis Odoo la liste maître de tous les magasins GMS (Statut, Tier, last_visit, next_visit, retard) — sans dépendre du fichier Excel.

**Le fichier `Displays Teatower B2B.xlsx` est désormais en archive read-only.** Source unique = Odoo.

### Logique de dérivation (résumée — détail dans le script)

**Statut Actif/Arret :**
- Arret si `sale_warn=block` ET `[ARRET YYYY-MM-DD]` dans `res.partner.comment`
- Actif sinon

**Tier (cycle visite) :**
| Tier | avg_mois (12m) | Cycle |
|---|---|---|
| A | ≥ 400 € | 21 j |
| B | 100-400 € | 28 j |
| C | 30-100 € | 42 j |
| X | < 30 € | 90 j |

**Override nouveau client** : si `first_so_date >= today - 90j` ET `so_count >= 1` → minimum Tier B (cycle 28j). Évite qu'une 1ʳᵉ implantation soit classée X faute d'historique.

**last_visit_effective** = max(
- max(`stock.picking` outgoing done où `partner_shipping_id` = magasin),
- max(`[VISITE YYYY-MM-DD]` parsés dans `res.partner.comment`),
- max(`sale.order.date_order` confirmé)
)

**next_visit** = `last_visit_effective + cycle_days`

### Convention "visite sans réassort"

Nicolas signale en conversation "Gilles est passé à X le YYYY-MM-DD sans réassort". On patche `res.partner.comment` du magasin avec `[VISITE YYYY-MM-DD Gilles — sans réassort]`. Le script parse ces tags. Voir memory `feedback-planning-visites-sans-reassort`.

**Passage RATÉ ≠ visite (Nicolas 19/11/2026)** : un tag `[VISITE … ] passage non fait / stop` (ou « pas fait », « pas possible », « fermé » juste après le tag) n’est PAS compté comme visite par `build_planning_pool.py`. Avant ce correctif, Delhaize Barchon (05/10, magasin fermé le lundi matin) paraissait visité et sortait des retards.

### Procédure

1. **Avant toute autre étape** : exécuter `build_planning_pool.py`. Sortie dans `data/planning_pool_<date>.{csv,md}`.
2. Lire en priorité la section OVERDUE du fichier markdown généré.
3. Confronter à : (a) exclusions ponctuelles (memory `project_*_no_visit_*`), (b) magasins confirmés visités S-1.
4. Logger dans `planning/LOG.md` le nb de candidats scannés ET intégrés à la queue.
5. **Si un Tier A ou B avec retard > 14j n'est pas intégré**, justifier explicitement le motif.

### Contexte

Règle instaurée le **2026-05-13** suite à l'omission **Delhaize Genval** (#5582, Tier B, cible 06/05, display quasi vide constaté Nicolas) : magasin jamais inscrit en queue S20 v1→v5. Investigation suite : **8 GMS implantés récemment** (Bertrix, Bièvre, Godinne, Manhay, Ath, Spar Namur NDB, Enghien, Hyper Ans) étaient absents du fichier Excel Displays, donc invisibles à toute génération de queue tant qu'on dépendait de ce fichier. Le script Odoo les récupère tous automatiquement. Plus aucun client GMS gagné par Jérôme ne peut tomber dans l'angle mort.

---

## 1. Devis non confirmés — JAMAIS dans le planning

**Règle dure** : un `sale.order` en état `draft` (devis) ou `sent` (devis envoyé) ne peut **pas** être la base d'une entrée de planning merchandiser (implantation, remplissage, visite).

- Seuls les **bons de commande confirmés** sont planifiables : `sale.order.state` ∈ { `sale`, `done` }.
- S'applique même si le devis contient des notes, commentaires ou un brief détaillé.
- **Raison** : un devis peut être annulé ou modifié. Planifier une implantation sur un devis fait perdre du temps au merchandiser si la commande ne se transforme pas en SO confirmée.

### Procédure

1. Avant d'ajouter une visite liée à un SO (queue ou planning hebdo) : **vérifier `state`** via XML-RPC.
   - `sale` / `done` → OK, planifiable.
   - `draft` / `sent` → **refuser l'entrée**, attendre confirmation du SO.
   - `cancel` → refuser et retirer toute entrée existante.
2. Si un devis se trouve dans une queue (`planning/queue_*.md`) ou dans le planning publié, **le retirer** et logger dans `planning/LOG.md`.
3. Une fois le devis confirmé (passage à `sale`), l'entrée peut être (re-)créée normalement.

---

## 2. Clients en statut "Arret" — EXCLUSION TOTALE

**Source officielle = Odoo** (mis à jour le 01/12/2026) : statut Arret = `sale_warn = 'block'` + `[ARRET YYYY-MM-DD]` dans `res.partner.comment`, dérivé par `build_planning_pool.py` (colonne `statut`). Le fichier `Displays Teatower B2B.xlsx` est une **archive read-only** (dernière modif 21/05/2026) : ne plus l'utiliser, cf. §0. Les feuilles ci-dessous sont l'ancienne source, pour mémoire.

- Feuilles : `Displays TT GMS` et `Displays TT Revendeurs`
- **Colonne A = Statut**. Valeurs connues : `Actif`, `Arret`.
- **Tout client avec statut = "Arret" ne doit plus être :**
  - livré (sale_warn = block dans Odoo, bloque toute nouvelle SO)
  - visité par le merchandiser (ne jamais apparaître dans `planning/queue_*.md` ni dans un planning hebdomadaire)

### Procédure à chaque run de planification

1. **Première étape — TOUJOURS** : lancer `build_planning_pool.py` et exclure toute ligne `statut = Arret`.
2. Le script exclut côté Odoo tout partenaire avec `sale_warn = 'block'` contenant `[ARRET` dans le champ `comment`.
3. Ne plus lire le fichier Excel Displays (archive figée au 21/05/2026).
4. Si un client "Arret" apparaît malgré tout dans une file `planning/queue_*.md`, **le retirer** et logger dans `planning/LOG.md`.

### Maintenance

- Quand Nicolas signale un nouvel arrêt, mettre à jour :
  - le fichier Excel (Statut → `Arret` + motif dans `Remarques`)
  - la fiche Odoo : `comment` (préfixe `[ARRET YYYY-MM-DD]`), `sale_warn = 'block'`, `sale_warn_msg`
  - les opportunités CRM ouvertes : **ne pas les toucher** (décision de Nicolas au cas par cas)

### Dernière synchro effectuée

- **2026-04-15** : 24 clients "Arret" extraits, 20 fiches Odoo mises à jour (comment + sale_warn), 4 non trouvés dans Odoo (AD Leuze 044908, Intermarché Farcienne INTERFAR, Intermarché Genval ULTRA FRAIS, Intermarché Rixensart Rixalilm). 0 opportunité CRM ouverte sur ces 20 partenaires.

---

## 3. JAMAIS de depassement horaire (REGLE DURE)

**Fenetre journee Gilles : 08:30 -> 17:00 (8h de travail + 30 min de pause = 8h30 total). JAMAIS depassee.**

### Application

1. Depart Baillonville : jamais avant **08:30**. Pause dejeuner : **30 min exactement**.
2. Pour chaque journee, calculer l'heure de retour estimee a la base (Baillonville 5377) en additionnant :
   - l'heure de fin de la derniere visite/implantation
   - le temps de trajet retour vers Baillonville
3. Si le retour estime depasse **17:00**, la derniere visite (ou l'avant-derniere si necessaire) doit etre :
   - deplacee a un autre jour de la meme semaine, OU
   - reportee a la semaine suivante
4. Lors de la generation du planning, **refuser** toute entree qui provoquerait un depassement — ne jamais inscrire une visite "sous reserve de validation".
5. Les implantations et les magasins eloignes de Baillonville (Enghien, Mons, Tournai, etc.) sont les premiers candidats au report si le timing est serre.
6. Afficher l'heure de retour de chaque jour avec mention « OK <=17:00 » dans le rendu.

### Contexte

Regle instauree le 15/04/2026 suite au depassement prevu pour l'implantation Delhaize Enghien (S05413) le lundi 20/04 (retour estime 17h25, +55min). L'implantation a ete reportee a la semaine du 27/04.

Historique plafond : 16h30 -> 16h45 (2026-05-29, Nicolas) -> **fenetre 08:30-17:00** (2026-06-04, Nicolas : « l'horaire de Gilles doit etre 8h + 30 minutes de pause donc 8h30. Donc 8h30 - 17h00. Il ne peut JAMAIS etre depasse »).

---

## 4. Responsable/contact absent — NE PAS planifier ce jour-la (REGLE DURE)

**Si le responsable ou contact cle d'un magasin est absent un jour donne, il est INTERDIT de planifier la visite ce jour-la.**

### Principe

Le merchandiser doit pouvoir interagir avec le responsable rayon ou le gerant pour :
- faire signer la reception du remplissage
- discuter de la commande suivante
- signaler des problemes (peremptions, produits manquants, facing)
- obtenir l'acces aux reserves si necessaire

Sans le responsable, la visite perd 50 a 80 % de sa valeur. Le merchandiser fait du remplissage "a l'aveugle" sans feedback ni possibilite de commande.

### Application

1. **Avant de planifier** : verifier le champ `comment` (Notes internes) de la fiche partenaire Odoo. Les contraintes connues sont du type :
   - "pas de passage le mercredi responsable absent"
   - "pas le jeudi car le responsable rayon n'est pas la"
   - "Monsieur Garnier absent les mercredis"
   - "Madame Galletas pas presente le jeudi"
2. **Si le contact est absent le jour prevu** : deplacer la visite a un autre jour de la semaine ou reporter a la semaine suivante.
3. **Exceptions** : si le magasin a un contact secondaire present ce jour-la (ex: Delhaize Ottignies — Mme Galletas absente jeudi mais Jolan Cailleu present), la visite est autorisee avec le contact secondaire.

### Contraintes connues au 2026-04-16

| Magasin | Contrainte | Source |
|---|---|---|
| Proxy Delhaize Ferrieres | Responsable absent le mercredi | Odoo comment |
| AD Soumagne | Mr Garnier absent les mercredis | Odoo comment |
| Delhaize Ottignies | Mme Galletas absente le jeudi (mais Jolan Cailleu present) | Odoo comment |
| CM Remouchamps | Responsable rayon absent le jeudi | Odoo comment |
| Proxy Delhaize Linthout | Pas de visite le mercredi | Odoo comment |
| CM Butgenbach | Pas de visite le mercredi | Odoo comment |
| AD Fosses-la-Ville | Pas de visite le mardi. Preference mercredi (Leslie presente toute la journee) | Odoo comment |
| Delhaize Barchon | Ferme le lundi matin, ouvre a midi | Odoo comment |
| ITM Anhee | Jamais le lundi, visite le matin | Odoo comment |
| ITM Hamoir | Pas mardi apres-midi ni mercredi | Odoo comment |
| CM Hannut (P.R.MACLEKY) | Visite uniquement le jeudi | Odoo comment |
| Delhaize Fragnee | Pas de visite le lundi | Odoo comment |
| Hyper Boncelles | Pas le mardi. Horaire 7h-11h30 | Odoo comment |
| ITM Villers-le-Bouillet | Mercredi ou vendredi matin | Odoo comment |
| CM Etterbeek Cinquantenaire | Ne souhaite PAS de suivi merchandiser | Odoo comment — EXCLU |
| Delhaize LLN | Mr Snaps absent le jeudi | Odoo comment |
| Spar Namur (NDB Diffusion, #122958) | Pas de visite le jeudi apres-midi — la zone devient pietonne, acces camionnette impossible. Jeudi matin OK | Odoo comment |

### Historique

- **2026-04-16** : regle creee suite au bug planning S20 v3 (Proxy Ferrieres planifie mercredi malgre responsable absent). Corrige en v4 (deplace au jeudi).
- **2026-09-03** : Spar Namur ajoute (Nicolas). Contrainte d'ACCES et non de contact : la
  rue passe en zone pietonne le jeudi apres-midi, la camionnette ne peut plus approcher.
  Une demi-journee suffit a bloquer un stop — les contraintes de ce type se notent avec
  le creneau, pas seulement le jour (cf. ITM Hamoir, Hyper Boncelles).

---

## 5. Cadences specifiques (overrides par magasin)

**Certains magasins ont une cadence de visite override, differente de leur Tier par defaut.**

| Magasin | Odoo ID | Tier | Cadence par defaut | Cadence override | Source |
|---|---|---|---|---|---|
| Distriparenthese - Intermarche Gosselies (6041) | 2927 | C | 50j (Tier C) | **28j (4 semaines)** | Nicolas 2026-04-20 |
| Lambertdis SRL - Spar Manhay (televente) | 122944 | B | 28j | **25j** (espacer les reassorts) | Nicolas 2026-06-10 |
| Affilie 043380 - Delhaize Frasnes-lez-Gosselies (merch force, lun/mer 11h-14h) | 128635 | - | Tier | **30j (passage mensuel demande par le magasin)** | Nicolas 2026-10-21 |
| AD Delhaize Fernelmont (Fernel-Dis SRL, mar/ven >= 13:20) | 2952 | - | Tier | **21j MAXIMUM — REGLE DURE §17** | Nicolas 2026-11-17 |
| INTERMADIS SA - Intermarche Hannut (matin uniquement, jamais le mercredi) | 121874 | A | 21j (Tier A) | **14j (passage toutes les 2 semaines demande par le magasin)** | Gilles 2026-11-19 / Nicolas 2026-11-19 |
| Affilie 046780 - Delhaize Recogne | 122091 | HIGH | 30j | **14j (passage toutes les 2 semaines demande par le magasin)** | Gilles / Nicolas 2026-12-15 |
| Affilie 041345 - Delhaize de Bouge | 114681 | HIGH | 30j | **14j MAXIMUM (exige par le magasin, §25)** | Gilles / Nicolas 2026-12-17 |

### Application

Lors de la generation du planning, si un magasin figure dans ce tableau, utiliser la cadence override au lieu de `max_days` du Tier. Un magasin est OVERDUE uniquement si `days_since_last > cadence_override`.

**IMPLEMENTE (2026-06-10)** : les overrides sont desormais codes dans les scripts
(`CADENCE_OVERRIDE_PID`) — `build_planning_pool.py` (merch) ET `build_televente_pool.py`
(televente, ou loge Spar Manhay). Pour ajouter un override, editer le dict par pid.

---

## 6. Autres regles (rappel depuis la skill)

- **Base** : Zone d'activite Nord 33, 5377 Baillonville
- **Horaire** : 08:30 - 17:00 (8h travail + 30 min pause — regle 04/06/2026, cf. §3)
- **Capacite** : 6 a 8 visites / jour (objectif maximisation), 25 min par visite/implantation
- **Hyper** : toujours le matin (avant 12h), jamais l'apres-midi
- **Exclusions Odoo permanentes** : "Delhaize Le Lion" et "Carrefour Belgium" (comptes centraux)
- **Remarques magasin** (champ `comment` Odoo) : contraintes jours/horaires obligatoires a respecter
- **Maximisation** : si un retour est prevu avant 14h30, ajouter des clients dans la zone jusqu'a la limite 17:00

---

## 7. Champs terrain merchandiser — CONTROLE STOCK / METHODE REASSORT / REGLE MAGASIN (REGLE DURE, 2026-06-10)

**Chaque magasin peut porter 3 infos terrain affichees sous lui dans la tournee. Source = tags dans `res.partner.comment` Odoo** (jamais un fichier separe). Le pool les parse (`build_planning_pool.py`), le rendu les affiche.

| Champ planning | Tag Odoo (dans `comment`) | Sens |
|---|---|---|
| **CONTROLE STOCK** | `[STOCK: reserve]` (ou `[STOCK: ailleurs ...]`) | Ou controler le stock AVANT remplissage (s'il y a du stock en reserve) |
| **METHODE REASSORT** | `[REASSORT: GUN]` (ou `manuel`, `bon papier`, ...) | Methode de remplissage attendue en magasin |
| **REGLE MAGASIN** | `[REGLE: etiquettes sur produits + antivol]` | Regle specifique magasin (etiquetage, antivol, acces reserve, ...) |

### Application

1. Un champ ne s'affiche **que s'il est renseigne** pour le magasin. **Pas de valeur par defaut** (pas de "GUN" automatique — Nicolas 10/06/2026).
2. Pour renseigner : ajouter le tag dans le champ Notes internes (`comment`) de la fiche Odoo. Plusieurs tags cohabitent avec `[VISITE]`, `[ARRET]`, `[IMPL]`, `[NO-MERCH]`.
3. Ces 3 champs **remplacent** les anciennes "notes / brief" verbeuses sous chaque magasin (cf. §8).

---

## 8. Format du planning — EPURE pour le merchandiser (REGLE DURE, 2026-06-10)

**Le planning publie est l'outil de terrain de Gilles. Il doit etre LISIBLE, pas un rapport.**

### Ce qu'on RETIRE

- **Le gros recap / la "reflexion" en haut** de chaque semaine (cartes de synthese Visites/Jours/Implantations/km, blocs `.alert` explicatifs de version, justifications de deplacement). Le merchandiser n'a pas besoin du raisonnement de l'agent.
- **Les notes/brief verbeux apres l'adresse** de chaque magasin (anciens `Brief : ...`, dump du `comment` Odoo).

### Ce qu'on GARDE — ligne magasin epuree

Sous chaque magasin, dans cet ordre, uniquement :
1. **Adresse**
2. **Contact** (regle "contacts visibles" — extrait du `comment` / contacts enfants, non tronque)
3. **CONTROLE STOCK** — si renseigne (§7)
4. **METHODE REASSORT** — si renseigne (§7)
5. **REGLE MAGASIN** — si renseigne (§7)
6. **Trajet Google Maps** (lien) — toujours

Le bandeau d'en-tete jour minimal (date, nb de stops, zone, heure de retour `OK <=17:00`) reste autorise : c'est operationnel, pas de la "reflexion".

---

## 9. Implantations — premiers stops + maximum 3/jour (REGLE DURE, 2026-06-10)

1. **Les implantations sont planifiees en PREMIERS stops de la journee.** Le materiel d'implantation (display, stock de lancement) charge dans la camionnette bloque la place pour le reste : il faut le sortir en premier. Une implantation tardive = camionnette bloquee toute la journee.
2. **Maximum 3 implantations par jour.** Au-dela, pas assez de place dans la camionnette pour charger tout le materiel + le reassort des autres visites.
3. Si un jour cumule >3 implantations candidates, en reporter a un autre jour de la semaine ou a S+1.
4. Combine avec §3 (horaire) : les implantations restent les premieres candidates au report si le timing serre (une implantation = plus longue qu'une visite).

---

## 10. Planning genere en cours de semaine — visites a venir NON faites (REGLE DURE renforcee, 2026-06-10)

**Quand on genere un planning (ex. le jeudi pour S+1), les visites deja planifiees mais PAS ENCORE EXECUTEES de la semaine courante (vendredi, voire le jour meme) ne doivent PAS etre traitees comme faites.**

1. Avant de tirer les candidats S+1, scanner les jours **restants** (non executes) de la semaine courante S(n) et **exclure leurs magasins** du nouveau planning (pas de doublon).
2. Ne jamais considerer un magasin "a jour" sur la seule base qu'il figure dans un planning futur : la source de "derniere visite" reste la derniere SO Odoo + tags `[VISITE]` (cf. §0), jamais un planning .md/.html.
3. Inversement, ne pas re-planifier en S+1 un magasin du vendredi S(n) en pensant qu'il est "en retard" : il va etre fait vendredi.

### Contexte

Regle initiale 28/05/2026 (incident doublon jour restant). Durcie le 10/06/2026 (Nicolas : "planning genere jeudi, bien faire attention que les visites du vendredi ne sont pas faites, pas toujours respecte").

---

## 11. Force merch — gros clients gardes pour Gilles (2026-06-10)

Certains gros clients que la regle de segmentation televente (refs<=10 OU dist>60km & refs<20) enverrait a tort chez Vanessa restent suivis **physiquement par Gilles**. Codes dans `build_televente_pool.py` (`FORCE_MERCH_PIDS` / `FORCE_MERCH_TOKENS`) — exclus du pool televente, donc presents en merch.

| Magasin | Odoo ID | Raison |
|---|---|---|
| KAIO Retail invest - Delhaize Ottignies | 3016 / 5649 / 6838 | Gros client, juste au-dela du seuil distance (Nicolas 10/06/2026) |
| Affilie 044725 - Delhaize Kraainem | 2914 | Gros client garde en merch (Nicolas 10/06/2026) |

---

## 12. Pools EXCLUSIFS merch / televente — recroiser AVANT de finaliser (REGLE DURE, 2026-06-10)

**Un magasin du pool televente (Vanessa) ne doit JAMAIS apparaitre dans le planning merch (Gilles), et inversement.** Pools exclusifs (cf. memory `project_televente_planning_vanessa`).

Le pool merch (`build_planning_pool.py`) exclut deja les pids televente. **MAIS** les magasins ajoutes a la main (reports S-1, demandes Nicolas/Jerome, "a implanter") court-circuitent ce filtre → ils DOIVENT etre recroises avec le dernier `televente_pool_*.csv`.

### Application

1. Avant de finaliser un planning merch : pour CHAQUE stop (surtout les ajouts manuels), verifier que son pid n'est pas dans `data/televente_pool_<date>.csv`.
2. **Exception : les IMPLANTATIONS restent toujours merch** (la pose physique est faite par Gilles), meme si le magasin est petit/loin → il basculera en suivi televente J+15 APRES l'implantation.
3. **Garde-fou automatique** : `build_planning_page.py` execute `check_pools_exclusifs()` a chaque generation — il extrait le `#pid` de chaque magasin et alerte `[!!!]` si un stop merch (non-impl) est dans le pool televente. Ne jamais publier avec une alerte non resolue.

### Contexte

Instauree le 10/06/2026 (Nicolas) apres oubli : City 2 #113997, CM Eupen Rotenberg #113634 (62 km / 19 refs) et ITM Genappe #2963 (70 km / 16 refs) — ajoutes en merch depuis des "reports S24" sans recroisement, alors qu'ils sont en pool televente. Garde-fou code dans la foulee.

---

## 13. Depots boutiques Teatower — JAMAIS le lundi (REGLE DURE, 2026-08-14)

**Aucun depot / reassort d'une boutique Teatower (Namur, Liege, Rocourt, Waterloo...) ne peut etre planifie un LUNDI.**

### Motif

Le colis doit etre prepare **la veille du depot**. La veille d'un lundi est un dimanche : l'entrepot est ferme, la commande ne peut pas etre preparee. Un depot lundi est donc structurellement impossible, pas juste inconfortable.

### Application

1. Un stop `k="livr"` (boutique Teatower) ne se place que du **mardi au vendredi**.
2. Le colis est prepare le **jour ouvre precedent** — a ecrire dans la `note` du stop (« Colis prepare le mardi 18/08 »).
3. Si la tournee geographique qui dessert la boutique tombe un lundi, **permuter la journee entiere** avec un autre jour de la semaine plutot que de detacher le depot : verifier d'abord que les magasins deplaces n'ont pas de contrainte de jour (`regle_magasin`, fiche Odoo).
4. Rappel §9 : une implantation deplacee avec la journee reste **1er stop** du nouveau jour, et le materiel se charge la veille de ce nouveau jour.

### Contexte

Instauree le 14/08/2026 (Nicolas). S34 avait Liege + Rocourt en depot le lundi 17/08. La semaine ayant ensuite ete ramenee a 3 jours (lundi-mardi-mercredi, jeudi/vendredi off), la regle s'applique en choisissant la **seule tournee sans depot pour le lundi** (Hesbaye/BW est) : depots Liege + Rocourt le mardi, Namur le mercredi.

---

## 14. Aucun client GMS sans contact — l'eloignement n'est PAS une excuse (REGLE DURE, 2026-09-02)

**Un client pro GMS ne peut jamais rester sans visite NI appel au motif qu'il est trop loin des tournees.**

Chaque magasin GMS actif doit etre couvert par **un** des deux pools, et couvert **dans les faits**, pas seulement sur le papier :
- soit **merch** (visite Gilles), soit **televente** (appel Vanessa) — jamais aucun des deux ;
- s'il reste dans le pool merch sans jamais etre retenu dans une tournee, il **doit** basculer en televente.

### Motif

Cas Delhaize Ath (#123144), 02/09/2026. Bon client (431 EUR/mois de CA reel, 690 EUR par commande), passe en « merch permanent cadence 15j » le 28/06. Il est ressorti du pool **chaque semaine** avec un retard croissant... mais n'a jamais ete retenu : c'est le **seul magasin du pool merch de tout le Hainaut occidental** (116 km, aucun voisin). Une journee pour un stop de 25 min perd systematiquement l'arbitrage face a une journee Liege ou Namur a 6-8 stops. Resultat : **2 mois sans aucun contact**, personne ne l'a vu.

Le pool l'a en plus sous-classe : `avg_mois` divise le CA par 12 mois alors que le magasin n'a que 4 mois d'anciennete → il apparaissait 74e/105 au lieu de 24e/105.

### Application — DEUX issues, pas trois

Nicolas, 02/09/2026 : « **Soit tu arrives a le caser dans le prochain planning, si pas, d'office il doit etre dans televente.** »

Il n'y a donc que deux sorties possibles, jamais « on verra la semaine prochaine » :
1. le magasin est **dans le planning merch** de la semaine → rien a faire ;
2. il n'y est pas → **bascule d'office en televente**.

### PREALABLE OBLIGATOIRE — lire Slack #merchandiser

**Une visite sans reassort ne laisse AUCUNE trace dans Odoo** (ni commande, ni picking). Le terrain la poste dans le canal Slack prive **`#merchandiser` (C08LK3W76S1)** : Gilles et Renato y ecrivent le nom du magasin suivi de « Pas besoin de remplir ».

Sans cette lecture, le garde-fou prend une visite reelle pour un oubli. Verifie le 02/09/2026 : sur les **9 magasins que l'automatisme voulait basculer, les 9 avaient ete visites** (Le Beau Rivage le 19/08, Fleron le 12/08, La Chasse / Nivelles / Boondael le 10/08, Ciney / Andenne le 14/08, LLN le 07/08, Gerpinnes le 04/08) — **100 % de faux positifs**.

Procedure : lire le canal sur la periode, puis poser les tags via
`scripts/slack_visites_vers_odoo.py` (tag `[VISITE AAAA-MM-JJ — sans réassort]`,
lu par `build_planning_pool.py`). **Aucune bascule ne se decide avant cette etape.**

### Procedure

1. **Lire `#merchandiser` et poser les tags `[VISITE …]`** (ci-dessus).
2. Generer le planning merch de la semaine (`planning_data.py` a jour).
3. Lancer `build_planning_pool.py` **et** `build_televente_pool.py`.
4. Lancer **`scripts/check_couverture_gms.py --apply`**. Il :
   - lit les pids **reellement planifies** dans `planning_data.py` (2 dernieres semaines, ou `--semaines=s37`) ;
   - sort tout magasin actif sans contact depuis > 30 j (ALERTE) / > 45 j (CRITIQUE) dans `data/alertes_couverture_<date>.csv` ;
   - ecrit les CRITIQUES **non planifies** dans `data/force_televente_auto.json`.
5. Relancer `build_televente_pool.py` puis `build_televente_page.py` : les bascules entrent dans le pool Vanessa, **prioritaires d'office** (elles ont deja ete oubliees une fois).

### Deux cas ou l'automatisme ne peut PAS trancher — arbitrage manuel

- **Magasin en `FORCE_MERCH_PIDS`** : le script le signale `BLOQUE` au lieu d'ecrire une bascule sans effet. Soit on le case au planning, soit on le retire de `FORCE_MERCH_PIDS`.
- **Client a arreter** : si le client ne vaut plus le contact, poser le tag `[ARRET` — decision de Nicolas, jamais automatique.

### Piege corrige le 02/09/2026 — casse des noms Odoo

`is_gms()` comparait les noms **en respectant la casse** : « DELHAIZE BOONDAEL » en capitales ne matchait pas le token « Delhaize  ». Le magasin basculait alors sur le pid de **facturation** au lieu du pid **magasin** → les deux pools travaillaient sur des pids differents, l'exclusivite sautait et la bascule automatique tombait a cote. Comparaison passee en `casefold()` : +10 magasins correctement rattaches, 0 sortant.

### Priorite televente

`PRIORITE_PIDS` dans `build_televente_pool.py` = magasins a ne pas louper. Ils remontent **en tete de la file d'appels** quel que soit leur retard et portent un badge rouge « ⚠️ PRIORITAIRE » avec le motif sur la page Vanessa.

### Etat au 02/09/2026

51 magasins sans contact depuis > 30 j, dont **43 critiques**, soit **10.252 EUR/mois de CA expose**. 8 sont isoles et relevent de la bascule televente.

---

## Liste complète des clients "Arret" au 2026-04-15

| Magasin | Société | Odoo ID | Motif |
|---|---|---|---|
| AD Leuze | Affilié 044908 - AD Leuze-Eghezée | NON TROUVÉ | Stop pour l'instant car pas assez de vente |
| AL DISTRIBUTION - Intermarché Monnaie | idem | 2776 | — |
| Carrefour market - Genval | idem | 7006 | Pas commandé depuis Avril 2025 |
| Carrefour Market Bertrix | Carrefour Market Bertrix SRL | 7883 | Plus de passage avant retour client |
| Delhaize Alsemberg | Affilié 040270 | 5427 | — |
| Delhaize Fort Jaco (Uccle) | Affilié 043185 AD Fort Jaco | 5446 | — |
| Delhaize Haccourt | DelHaccourt SRL | 2910 | Mme Daniels refuse le display (trop cher, bcp de perte) |
| Delhaize Hankar | Affilié 043870 | 5686 | Ne continue pas la collaboration |
| Delhaize LEOPOLD III | Affilié 044765 | 5772 | — |
| Delhaize Mozart | Affilié 045630 | 5543 | Commande annulée, pas assez de place. Client à relancer |
| Delhaize Braine l'Alleud | Affilié 041395 | 5645 | Stand by — Coraline/Romain souhaitent être contactés |
| Delhaize De Fré | Affilié 042405 | 5539 | Client évalue s'il continue (contact Mme Turk avant prochain passage) |
| Delhaize Waterloo | Affilié 049385 | 5573 | Baisse de vente depuis ouverture Waterloo ; pense arrêter |
| Intermarché Couillet | Coudis SA | 2850 | Arrête — plus de vol que de vente |
| Intermarché Eghezee | SA MOFER | 3213 | Stop — réorg, trop de fournisseurs. Relancer à l'arrivée thés glacés |
| Intermarché Farcienne | INTERFAR | NON TROUVÉ | Magasin fermé définitivement en janvier 2025 |
| Intermarché Genval | S.A. ULTRA FRAIS | NON TROUVÉ | — |
| Intermarché Gozée | CAP GOZEE | 2845 | Plus intéressé par la gamme. Client perdu |
| Intermarché Lambusart | SA LAMBUSIM | 3212 | Plus intéressé. Client perdu |
| Intermarché Rixensart | Rixalilm | NON TROUVÉ | — |
| Intermarché Bois de Villers | DISESM SA | 2923 | Mail 23/01/2026 — arrêt collab |
| Intermarché  Braine l'alleud | Magbraine.SA | 3116 | Nouveau gérant, Jérôme doit reprendre contact avant prochaine visite |
| Intermarché Andenne | Distrifresh SRL | 2925 | Nouveau gérant ; magasin stop la gamme TT |
| Intermarché Uccle | VDK FOOD RETAIL | 116724 | Voudrait qu'on reprenne la marchandise ; suivi Jérôme avant prochaine visite |

---

## 15. Livraison centrale Intermarché — chaque VENDREDI AVANT 10:00 (REGLE DURE, 2026-11-03)

**Chaque semaine, le vendredi, 1er stop : livraison de la commande centrale Intermarché** (partner #124363, adresse de livraison #124364 « 439 - ITM Alimentaire Belgique », Rue du Colombier 9, 6041 Gosselies). Arrivée **avant 10:00** (départ 08:30, ~67 min).

**Hors pools (Nicolas 19/11/2026)** : la centrale (#124363 et #124364) n’est **ni dans le pool merchandiser ni dans le pool télévente** (`PLATEFORME_PIDS` dans `build_planning_pool.py` ET `build_televente_pool.py`). Elle n’apparaît que comme stop fixe de livraison du vendredi.

1. Stop `k="livr"`, badges `Centrale Intermarché` + `AVANT 10:00`, regle : passer par la LOGE DE GARDE puis livrer à la RÉCEPTION DE L'ENTREPÔT (+32 71 25 72 65).
2. N° SO : la commande de la semaine (la centrale commande en général le lundi/mardi) — à reporter dès sa création ; colis chargé la veille.
3. La tournée du vendredi part donc de Gosselies : construire la journée en conséquence (Hypers toujours avant 12:00).
4. **À INSCRIRE EN S47 — vendredi 20/11/2026, 1er stop : grosse commande S06458** (réf. centrale 06437447, 186 colis SRP + 33 displays EM0106), Base de Gosselies (Superlog), Rue du Colombier 9, 6041 Gosselies. À ajouter à la main : Odoo la marque déjà livrée, la détection des commandes ouvertes ne la remontera pas. Chargement la veille, à regrouper avec la commande de la semaine.

Contexte : Nicolas 03/11/2026 (« prévois le vendredi avant 10H la commande centrale Intermarché. Prévois chaque fois ça »).

## 16. Responsable absent à la visite merch → urgence télévente le jour ouvré suivant (REGLE DURE, 2026-11-04)

Quand le merch (Gilles/Renato) poste dans **#merchandiser** que le **responsable n'était pas là** (« pas de responsable sur place », « responsable pas là / en réunion / en formation », « Madame X absente », « personne pour valider la commande »…), le magasin doit être **appelé par Vanessa le jour ouvré suivant**, quel que soit son pool (merch ou télévente).

1. Détection automatique à l'import Slack de 18h (`slack_photos_vers_odoo.py` → `televente_urgences.detecter_absence`) ; tag sur la fiche : `[URGENCE TELEVENTE AAAA-MM-JJ visite AAAA-MM-JJ] …` (1re date = jour de l'appel, week-end et fériés sautés).
2. `televente_urgences.py` → `data/televente_urgences.json` ; `build_televente_page.py` place l'urgence **en tête du jour, hors quota** des 6 appels, + encart 🚨. Le magasin est retiré de la file normale (pas de double appel).
3. Clôture automatique : commande confirmée depuis la visite, tag `[APPEL date]`, ou note de Vanessa dans le chatter. Non traitée → badge « en retard », visible 7 jours.
4. Ignoré : consignes conditionnelles (« si Valentin n'est pas là… ») et contraintes permanentes (« responsable jamais là le jeudi » → c'est du `[LOGISTIQUE]`).
5. Magasin ambigu (2 magasins même commune) : relancer l'import avec `--corriger "JJ/MM|début du libellé=pid"`.

Contexte : Nicolas 04/11/2026 (« si le client a été visité aujourd'hui mais le responsable n'était pas dispo, alors crée l'urgence dans le planning télévente au lendemain »).

## 17. AD Delhaize Fernelmont — passage au plus tard tous les 21 jours (REGLE DURE, 2026-11-17)

**AD Delhaize Fernelmont (Fernel-Dis SRL, Odoo #2952) IMPOSE un passage merch toutes les 3 semaines. Au-delà, le magasin arrête la collaboration** (le dernier intervalle a été jugé trop long). Règle à ne JAMAIS déroger.

1. Écart maximum entre deux visites = **21 jours calendrier** (visite au plus tard à J+21 de la précédente, jamais après). Si la date tombe un jour impossible (férié, journée annulée, hors créneau), on avance la visite, on ne la recule jamais.
2. Créneau du magasin : **mardi ou vendredi, à partir de 13:20** (contrainte inchangée).
3. Priorité absolue dans tout planning (hebdo et prévisionnel) : passe avant les remplissages et ne peut jamais être retiré pour faire de la place, ni reporté. Seuls la centrale Intermarché du vendredi (§15) et les reprises forcées le précèdent dans l'ordre de construction.
4. Code : `CADENCE_OVERRIDE_PID[2952] = 21` dans `scripts/build_planning_pool.py` ; `HARD_CYCLE` dans `planning/_forecast_s48_s52.py` (visite placée au plus tard le jour d'échéance ; alerte `[!!!] REGLE DURE §17` si non placée).
5. Contrôle à chaque génération : date de la dernière visite (Slack #merchandiser + SO) + 21 j ≥ date de la prochaine visite planifiée.


---

## 18. Boutiques Teatower — 1er stop, au pire 2ème (REGLE DURE, 2026-11-19)

**Tout passage dans une boutique Teatower (Waterloo, Namur, Liège, Rocourt) dans la tournée de Gilles est placé en 1er stop, au pire en 2ème. Jamais plus loin.** (Nicolas 19/11/2026)

1. Le vendredi, la centrale Intermarché (§15) reste le 1er stop → la boutique Waterloo est le **2ème** (Gosselies → Waterloo ≈ 35 min, arrivée ~10:58, la boutique ouvre à 10:00).
2. Les autres jours, boutique en 1er stop, mais l'arrivée doit respecter l'ouverture (Waterloo 10:00) : si un départ 08:30 la fait arriver trop tôt, mettre un magasin proche en 1er et la boutique en 2ème.
3. Si l'ordre imposé fait déborder la journée (retour > limite), on retire un remplissage, jamais le dépôt boutique.
4. Rappels : jamais de dépôt le lundi (§13) ; Namur / Liège / Rocourt sont livrés en fin de journée par Marvin dès S49 (hors tournée Gilles, non concernés).
5. Code : `planning/_forecast_s48_s52.py` force `TT_WATERLOO` en position 1-2 lors de la construction des journées.

---

## 19. Classes Pareto TOP / HIGH / MEDIUM / LOW — rythme de passage (REGLE DURE, 2026-11-20)

**Le rythme de visite merch vient du rang du magasin en CA 12 mois, plus du Tier A/B/C/X.** Découpage proposé par JN Tilman (mail 17/11/2026), validé par Nicolas le 20/11/2026.

| Classe | Rangs | Rythme | Report |
|---|---|---|---|
| **TOP** | 1-11 | **tous les 15 jours** (2 / mois) | **jamais reporté** |
| **HIGH** | 12-32 | **tous les mois** (30 j) | **jamais reporté** |
| MEDIUM | 33-70 | tous les 2 mois (60 j) | reportable |
| LOW | 71 et + | tous les 3 mois (90 j) | reportable, candidat télévente |

1. Le rang est recalculé à chaque run de `build_planning_pool.py` (colonnes `rang` et `classe` du CSV), sur les magasins suivis (Actif + Télévente). Arrêt, [NO-MERCH] et plateforme ne prennent pas de place dans le classement.
2. Priorités : override magasin (§5) > nouveau client ≤ 90 j (28 j max) > classe. Exception : les overrides « délai maximum » (`CADENCE_MAX_PIDS`, Fernelmont 21 j §17) gardent le plus court des deux → Fernelmont, TOP, passe à 15 j.
3. Quand une semaine est pleine, on retire d'abord un MEDIUM ou un LOW, jamais un TOP ou un HIGH dû. Code : `planning/_forecast_s48_s52.py` donne 2000 points aux TOP/HIGH dus (1000 aux autres), la réparation les replace en priorité.
4. Charge attendue : ~79 passages / mois (TOP 19, HIGH 22, MEDIUM 19, LOW 19), contre ~90 aujourd'hui → la capacité libérée va d'abord aux TOP/HIGH en retard.
5. Application : à partir de la génération du planning S49. S48 (déjà publié) n'est pas regénéré.
6. Points ouverts (décision Nicolas) : AD Soumagne #2915 (n°1 en CA) est [NO-MERCH] depuis le 29/05 ; Carrefour Market Beauraing #2905 (TOP) est en FORCE_TELEVENTE depuis le 15/07 → hors visites tant que ces décisions tiennent.


---

## 20. Appels RELAIS télévente pour les MEDIUM et LOW (REGLE DURE, 2026-11-20)

**Les magasins MEDIUM et LOW (§19) sont visités moins souvent par Gilles (60 / 90 j). Entre deux visites, Vanessa les appelle pour vérifier le rayon et prendre une commande.** (Nicolas 20/11/2026)

| Classe | Visite merch | Appels relais Vanessa |
|---|---|---|
| MEDIUM | tous les 60 j | 1 appel à **J+30** après la dernière visite |
| LOW | tous les 90 j | 2 appels, à **J+30** et **J+60** |

1. Les magasins **restent dans le pool merch** (statut Actif) : le relais n'est PAS une bascule en télévente, l'exclusivité des pools (§12) ne change pas.
2. Pas d'appel relais si une visite merch tombe dans les 7 jours, si le magasin est dans le planning merch de la semaine, ou si un `[APPEL date ...]` a déjà été noté pour ce relais.
3. Une commande prise par téléphone met à jour la dernière visite (dernière SO) : le cycle repart de là.
4. Priorité dans la journée de Vanessa : urgences > appels télévente dus > **relais merch** > win-back. Les relais au-delà de la capacité (6/jour) passent en S+1.
5. Code : `RELAIS_JOURS` + `relais_merch()` dans `scripts/build_televente_page.py` ; la colonne `last_appel` vient de `build_planning_pool.py` (tags `[APPEL AAAA-MM-JJ ...]`). Carte bleue « 🔁 relais MEDIUM / LOW » dans la page télévente.
6. Charge : ~10 relais par semaine en régime normal ; la 1re semaine (S48) rattrape un stock de 17.

## 21. Delhaize Embourg (#2909) — passage le LUNDI UNIQUEMENT (REGLE DURE, 2026-11-26)

Consigne de Nicolas du 26/11/2026 : les passages merchandiser chez Delhaize Embourg
(DelEmbourg SRL, Voie de l'Ardenne 57, 4053 Embourg) se font **uniquement le lundi**.
Jamais un autre jour, même en rattrapage ou pour boucher un trou de tournée.

- Odoo : tag `[REGLE: passage merchandiser LE LUNDI UNIQUEMENT (Nicolas 26/11/2026)]`
  dans `res.partner.comment` → remonte dans la colonne `regle_magasin` du pool.
- Générateur prévisionnel : `CONSTR["2909"] = dict(days={0})` dans `_forecast_s48_s52.py`.
- Contrôle au 26/11 : S49-S52 → seul passage prévu le lundi 14/12 (S51), conforme.

## 22. Carrefour Hyper Ans (#121818) — livraison par la RÉCEPTION avec cachet (REGLE DURE, 2026-12-10)
Le back-office de l'Hyper Ans exige (mail du 10/12/2026) : toute marchandise passe par la **réception**, est contrôlée par un **réceptionnaire**, et le **bon de livraison porte le cachet du service**. Une livraison qui ne respecte pas ce contrôle **sera refusée**.
- Chaque visite avec réassort ou livraison à Ans : prévoir le temps d'attente à la réception (déjà constaté : réception pleine) ; ne jamais remplir le rayon sans BL cacheté.
- Tag Odoo `[REGLE: …]` posé sur #121818 → affiché sous le magasin à chaque planning. Garder aussi : matin obligatoire, jamais le vendredi.

## 23. Carrefour Market Remouchamps (#5878) — note « **n** » à chaque passage (REGLE DURE, 2026-12-14)
Consigne de Nicolas du 14/12/2026 : à chaque passage chez CM Remouchamps, le planning affiche en note un **n** en gras.
- Automatique : `NOTES_FIXES` dans `scripts/build_planning_page.py` (clé = pid Odoo), en plus de la note du jour.

## 24. Aucun magasin client hors des deux listes (REGLE DURE, 2026-12-17)
Cas déclencheur : Carrefour Florenville, client actif, n'était ni chez Gilles ni chez Vanessa. Les scripts cherchaient « Carrefour Market / Hyper / Express » ; la fiche s'appelle « UNIC S.A. Carrefour Florenville ». Le contrôle §14 ne voyait rien : il part des listes, pas d'Odoo.
1. **Une seule règle de reconnaissance** : `scripts/gms_match.py`, utilisée par les deux pools (enseigne seule, sans casse ni accents, fautes courantes comprises). Ne plus remettre de liste de libellés dans un autre script.
2. **Fiches en double / contacts de livraison** : `ALIAS_PIDS` dans `gms_match.py` → les commandes comptent pour la fiche de référence.
3. **Contrôle obligatoire après les deux pools** : `scripts/check_angles_morts.py`. Il part des commandes Odoo sur 24 mois et sort (a) les magasins dans aucune liste, (b) les magasins télévente sans contact depuis plus de 90 jours. Ne pas publier un planning sans avoir tranché chaque ligne (a) : liste merch, liste télévente, `[ARRET` ou `EXCLUSIONS` avec motif.
4. **Un prioritaire télévente a toujours un créneau**, même au-delà de 90 jours de retard (avant, il tombait dans le bloc win-back, sans jour).
5. Les rappels notés par Vanessa (« RETEL … ») doivent être convertis en tags `[APPEL …]` avant chaque génération, sinon la file ne les voit pas.

## 25. Delhaize Bouge (#114681) — passage tous les 14 jours + stock en réserve (REGLE DURE, 2026-12-17)
Le magasin veut absolument un passage **tous les 14 jours** (Gilles et Nicolas, 17/12/2026). Ne jamais le reporter au-delà ; si le 14e jour est férié ou complet, passer **avant**.
- Note affichée à chaque passage : « **Vérifier le stock en réserve avant de remplir** » (`NOTES_FIXES` dans `scripts/build_planning_page.py`).
- Code : `CADENCE_OVERRIDE_PID[114681] = 14` ; `FORCE_MERCH_PIDS` (jamais en télévente).

## 26. AD Delhaize Fernelmont (#2952) — « Stock à vérifier avant remplissage » à chaque passage (REGLE DURE, 2026-12-21)
À la demande de Marie (magasin), transmise par Nicolas le 21/12/2026 : le merchandiser vérifie le stock avant de remplir.
- Note affichée à chaque passage : « **Stock à vérifier avant remplissage.** » (`NOTES_FIXES` dans `scripts/build_planning_page.py`).
- S'ajoute au §17 (21 j maximum, mar/ven ≥ 13:20).

## 27. Delhaize Amay (#124178) — ARRÊT (2026-12-21)
Nicolas, 21/12/2026 : « Delhaize Amay stop ». Fiche Odoo : `[ARRET 2026-12-21]` + `sale_warn = block`. Plus de livraison, de visite ni d'appel télévente (était dans le pool télévente de Vanessa).

## 28. Page planning = semaine en cours + les 2 suivantes (REGLE DURE, 2026-12-28)

- Nicolas 28/12 : la page publiée affiche uniquement la semaine en cours et les 2 prochaines. Filtre automatique dans `build_planning_page.py` (`semaines_affichees`), à la génération.
- `planning_data.WEEKS` garde les semaines passées : le contrôle des visites et la check-list Slack les lisent. Ne pas les retirer.
- Identifiants 2027 : `s1`, `s2`… (sans zéro), comme la page télévente.
