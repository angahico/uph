# uph chez Angahi — comment ce depot est organise

## Deux branches, deux roles

```
develop  ──  miroir exact de l'editeur d'origine (Sendipad).
             ☠️ ON N Y ECRIT JAMAIS. C'est notre point de comparaison.
             Si on y touche, on ne peut plus savoir ce que l'editeur a change.

angahi   ──  notre branche par defaut. Nos adaptations vivent ici,
             posees PAR-DESSUS develop.
```

**Pour recuperer le travail de l'editeur :**

```bash
git checkout develop
git pull                    # develop suit l'amont
git checkout angahi
git merge develop           # on rapproche, on regle les conflits, on teste
```

## ☠️ Deux regles qui ont coute cher

### 1. Jamais deux fichiers qui ne different que par la casse

Ce depot a porte, pendant des mois, `uph/party/` **et** `uph/Party/`. Sous
Linux ce sont deux dossiers ; sous Windows et macOS, un seul. Consequences
constatees le 27/08/2026 :

- Une copie sur Windows arrivait **amputee** : 97 fichiers au lieu de 182.
  L'application semblait n'avoir aucun DocType.
- Python chargeait le meme fichier **deux fois**, sous deux noms de module,
  produisant **deux classes `PartyMaster` distinctes en memoire**. Un
  `isinstance()` aurait echoue selon le chemin d'import emprunte.

Avant de creer un fichier, verifier qu'aucun homonyme a la casse pres
n'existe :

```bash
git ls-files | awk '{print tolower($0)}' | sort | uniq -d
```

Cette commande doit ne rien afficher.

### 2. Ne jamais renommer en masse dans notre branche

Le renommage `party/` -> `Party/` touchait ~90 fichiers. Il n'apportait rien :
Frappe cherche `party` (minuscule) pour le module `Party`, et les 32 imports
du code utilisaient deja `uph.party.*`. Mais il garantissait un conflit a
**chaque** future mise a jour de l'editeur touchant l'un de ces 90 fichiers.

> Dans un fork qu'on maintient des annees, un renommage de masse est la chose
> la plus chere qu'on puisse porter — et souvent la moins utile.

## Ce qui depend de ce depot, ailleurs

`angahi_customizations/overrides/party_master.py` surcharge la classe
`PartyMaster` (`override_doctype_class`). Il porte :

- la **numerotation monotone** — un numero d'identite n'est jamais reutilise
  (incident 1320000013, 08/07/2026) ;
- la **normalisation E.164 des telephones** et l'unicite « 1 telephone =
  1 Party Master » (doublon BLEDJA CLAUDE-ROLANDE KOUADIO).

☠️ Il importe `uph.party.doctype.party_master.party_master` — **minuscule**.
Toute modification du chemin dans ce depot casse ce garde-fou d'identite.
