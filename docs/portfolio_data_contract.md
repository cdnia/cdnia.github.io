# Contrat de données — Child Protection Information Management

**Version du contrat :** 1.  
**État :** format utilisé par le générateur et le site web publié.

## 1. Objectif et périmètre

Le portfolio utilise un fichier JSON généré à partir du CSV consolidé par le
moteur Python. Les indicateurs sont calculés en JavaScript à partir de ce fichier.
Le traitement Python est exécuté séparément du site web, qui reste statique.

Le contrat v1 couvre uniquement le scénario synthétique de mars 2025 fourni par
le projet. Il ne définit pas un format universel pour des données humanitaires.
Aucune donnée personnelle réelle, donnée brute individuelle, clé secrète ou
information de connexion ne doit être publiée.

## 2. Chaîne et responsabilités

```text
Dépôt Python -> validation -> consolidation -> export CSV
                                             |
                                             v
                      conversion contrôlée CSV vers JSON
                                             |
                                             v
                          assets/data/cpim_demo.json
                                             |
                                             v
                     filtres et graphiques du portfolio
```

Le CSV consolidé est le résultat de référence du moteur Python. Le fichier JSON
est généré à partir du CSV pour l’affichage des résultats. Il ne remplace ni les
fichiers sources, ni la validation Python, ni les règles d’approbation des soumissions.

Emplacement dans `cdnia.github.io` : `assets/data/cpim_demo.json`.
Ce fichier est généré par `scripts/generate_cpim_demo.py`.

## 3. Structure JSON

L'objet racine comporte exactement quatre propriétés obligatoires :

| Propriété | Type | Règle |
| --- | --- | --- |
| `schema_version` | entier | `1` |
| `data_kind` | chaîne | `synthetic` |
| `source` | objet | Provenance de l'export CSV |
| `rows` | tableau d'objets | Lignes consolidées, sans doublon de clé |

L'objet `source` comporte exactement trois propriétés obligatoires :

| Propriété | Type | Règle |
| --- | --- | --- |
| `repository` | chaîne | URL canonique du dépôt Python indiquée dans l'exemple |
| `commit` | chaîne | SHA Git complet : 40 caractères hexadécimaux minuscules |
| `csv_sha256` | chaîne | SHA-256 des octets exacts de l'export CSV : 64 caractères hexadécimaux minuscules |

Le commit doit correspondre à l'état réellement utilisé pour produire le CSV.
Avant et après l’export, le générateur vérifie l’URL du dépôt Git distant, le
commit de référence et l’absence de modifications locales (y compris les
changements indexés et les fichiers non suivis non ignorés). Il exécute le moteur
à partir d’une archive Git temporaire des sources et des données de ce commit. Une empreinte ou un
identifiant déclaré ne prouve pas à lui seul l'origine du fichier.

Chaque objet de `rows` conserve exactement les cinq colonnes du CSV :

| Propriété | Type | Valeurs autorisées pour le scénario v1 |
| --- | --- | --- |
| `reporting_period` | chaîne | `2025-03` |
| `area_code` | chaîne | `ZONE_A`, `ZONE_B`, `ZONE_C` |
| `activity_code` | chaîne | `ACT_COMMUNITY_AWARENESS`, `ACT_GROUP_PSYCHOSOCIAL` |
| `indicator_code` | chaîne | `IND_PARTICIPATIONS`, `IND_SESSIONS_HELD` |
| `total_value` | entier | De 0 à 9 007 199 254 740 991 inclus, sous réserve de la limite des sommes |

La clé unique est le quadruplet `(reporting_period, area_code, activity_code,
indicator_code)`. Pour ce scénario, les 12 combinaisons attendues doivent être
présentes exactement une fois (3 zones × 2 activités × 2 indicateurs).
Cette contrainte est propre à la démonstration v1 et ne doit pas être imposée
aux autres lots que le moteur Python peut traiter.

La valeur numérique `0` est autorisée. Une ligne manquante, une valeur JSON
`null`, une chaîne numérique, un booléen ou une valeur négative sont refusés ;
ils ne sont pas remplacés par zéro.

Les totaux par indicateur sur l'ensemble des lignes doivent également rester
dans la plage des entiers sûrs de JavaScript (jusqu'à 9 007 199 254 740 991).

## 4. Exemple complet de référence

Exemple de référence établi à partir de l'export CSV du 5 décembre 2026,
associé au commit Python indiqué dans `source`. Le champ `csv_sha256` contient
l'empreinte SHA-256 de cet export. L'exemple décrit la sortie de référence
attendue du générateur.

```json
{
  "schema_version": 1,
  "data_kind": "synthetic",
  "source": {
    "repository": "https://github.com/cdnia/child_protection_information_management",
    "commit": "73ef3373c8e0949d6e09c0c1e02688eb819ebb08",
    "csv_sha256": "6e53899e0e08d1c4ca1952110b7cd05848f4bd2eef3122ec03b48ad8be801ea6"
  },
  "rows": [
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_A",
      "activity_code": "ACT_COMMUNITY_AWARENESS",
      "indicator_code": "IND_PARTICIPATIONS",
      "total_value": 220
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_A",
      "activity_code": "ACT_COMMUNITY_AWARENESS",
      "indicator_code": "IND_SESSIONS_HELD",
      "total_value": 8
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_A",
      "activity_code": "ACT_GROUP_PSYCHOSOCIAL",
      "indicator_code": "IND_PARTICIPATIONS",
      "total_value": 75
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_A",
      "activity_code": "ACT_GROUP_PSYCHOSOCIAL",
      "indicator_code": "IND_SESSIONS_HELD",
      "total_value": 5
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_B",
      "activity_code": "ACT_COMMUNITY_AWARENESS",
      "indicator_code": "IND_PARTICIPATIONS",
      "total_value": 180
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_B",
      "activity_code": "ACT_COMMUNITY_AWARENESS",
      "indicator_code": "IND_SESSIONS_HELD",
      "total_value": 6
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_B",
      "activity_code": "ACT_GROUP_PSYCHOSOCIAL",
      "indicator_code": "IND_PARTICIPATIONS",
      "total_value": 45
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_B",
      "activity_code": "ACT_GROUP_PSYCHOSOCIAL",
      "indicator_code": "IND_SESSIONS_HELD",
      "total_value": 3
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_C",
      "activity_code": "ACT_COMMUNITY_AWARENESS",
      "indicator_code": "IND_PARTICIPATIONS",
      "total_value": 100
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_C",
      "activity_code": "ACT_COMMUNITY_AWARENESS",
      "indicator_code": "IND_SESSIONS_HELD",
      "total_value": 4
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_C",
      "activity_code": "ACT_GROUP_PSYCHOSOCIAL",
      "indicator_code": "IND_PARTICIPATIONS",
      "total_value": 32
    },
    {
      "reporting_period": "2025-03",
      "area_code": "ZONE_C",
      "activity_code": "ACT_GROUP_PSYCHOSOCIAL",
      "indicator_code": "IND_SESSIONS_HELD",
      "total_value": 2
    }
  ]
}
```

## 5. Calculs du site

Tous les filtres utilisent le même fichier JSON. Les lignes retenues dépendent
de l’activité sélectionnée :

| Filtre | Sélection |
| --- | --- |
| Toutes | Toutes les lignes |
| Sensibilisation | `activity_code == ACT_COMMUNITY_AWARENESS` |
| Soutien psychosocial | `activity_code == ACT_GROUP_PSYCHOSOCIAL` |

Pour les lignes sélectionnées :

- Participations : somme des `total_value` de `IND_PARTICIPATIONS` uniquement.
- Séances : somme des `total_value` de `IND_SESSIONS_HELD` uniquement.
- Lignes consolidées : nombre de lignes retenues, chacune correspondant à une clé distincte.
- Barres par zone : somme des participations pour chaque `area_code`.

Le nombre de participations ne correspond pas nécessairement au nombre de personnes distinctes.
Les séances et les participations ne doivent jamais être additionnées entre elles.
Les libellés français restent dans la présentation du site ; les codes techniques
sont conservés dans les données.

L'échelle des barres reste commune à tous les filtres : maximum des totaux par
zone toutes activités confondues, arrondi au multiple de 100 supérieur ou égal,
avec un minimum de 100 pour éviter une division par zéro. Si l'arrondi dépasse la plage
d'entiers sûrs de JavaScript, le jeu de données doit être refusé pour cette vue.
Avec ce scénario, l'échelle est de 0 à 300.

### Résultats de référence

| Filtre | Participations | Séances | Lignes consolidées | Zone A | Zone B | Zone C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Toutes | 652 | 28 | 12 | 295 | 225 | 132 |
| Sensibilisation | 500 | 18 | 6 | 220 | 180 | 100 |
| Soutien psychosocial | 152 | 10 | 6 | 75 | 45 | 32 |

Ces valeurs servent de référence pour les tests. Elles ne doivent pas être
affichées à la place des résultats en cas d’échec du chargement.

## 6. Exigences de validation et gestion des erreurs

Le générateur contrôle les colonnes CSV, les clés, les types, la période,
les codes, l’absence de doublons et la présence de toutes les combinaisons
attendues. Il refuse un CSV invalide : il ne produit pas de résultats partiels
et ne corrige pas automatiquement les valeurs. Cette validation du CSV ne
remplace pas les contrôles effectués par le moteur Python avant l’export.

Le navigateur vérifie le succès de la réponse HTTP, la validité du JSON
et le respect du contrat v1 avant d'afficher les résultats calculés.
En cas d'erreur, il affiche « Impossible d’afficher les résultats. »,
consigne le diagnostic technique dans la console JavaScript et désactive
les filtres. Les compteurs restent indisponibles et la provenance est masquée.
Aucune ancienne valeur ni aucun zéro ne doit remplacer les résultats manquants.
Les informations sur la source proviennent du fichier JSON ; elles ne constituent
pas une preuve cryptographique d’authenticité.

Le JSON généré est déterministe : UTF-8 sans BOM, fins de ligne LF, lignes
triées par leur clé, ordre de propriétés stable, indentation de deux espaces et
fin de fichier avec un saut de ligne. La version 1 ne contient pas d’horodatage
de génération. La période des rapports est conservée dans les lignes.

## 7. Génération, consultation locale et limites

### Génération

Prérequis : Git, Python 3.13 et une copie locale du dépôt Python au commit de
référence, sans modifications locales ni fichiers non suivis non ignorés.
Le dépôt distant `origin` doit correspondre au dépôt indiqué dans `source`.
Depuis la racine du portfolio, exécuter (en adaptant le chemin) :

```sh
python3.13 -B -S -m unittest discover -s tests -v
python3.13 -B -S scripts/generate_cpim_demo.py --python-repo /chemin/vers/child_protection_information_management
```

Le générateur utilise uniquement la bibliothèque standard Python et Git. Il
ne télécharge pas de dépendances, ne modifie pas le dépôt source et ne dépend
pas d'un ancien export. Les tests de conversion et d'intégration avec un dépôt
fictif ne remplacent pas la génération avec le moteur de référence.

Si le fichier JSON existe déjà avec un contenu identique, il est conservé.
Si son contenu est différent, le générateur refuse de le remplacer. La provenance
repose sur le dépôt local de confiance et l'interpréteur utilisé ; elle ne
constitue pas une signature cryptographique.

### Consultation locale

Pour consulter le site localement, utiliser un serveur HTTP qui sert la racine
de `cdnia.github.io`. Le chargement du JSON utilise `fetch()` ; l’ouverture
directe des pages via `file://` n’est pas prise en charge. Le serveur local doit
écouter uniquement sur une adresse de boucle locale, par exemple `127.0.0.1`,
sans être accessible depuis le réseau local.

Depuis la racine du portfolio, démarrer un serveur local :

```sh
python3.13 -m http.server 8000 --bind 127.0.0.1
```

Ouvrir `http://127.0.0.1:8000/` dans le navigateur. Les résultats numériques
de la page d’accueil et du résumé de l’étude de cas sont calculés à partir
du JSON chargé. Les exemples de règles métier restent des illustrations
fixes du scénario de référence. En cas de chargement impossible ou invalide,
les compteurs restent indisponibles et les filtres sont désactivés.

Les tests des calculs, de la validation du JSON et des interactions avec une
interface simulée utilisent le module `node:test`, sans dépendance externe
(Node.js 22.16 ou ultérieur) :

```sh
node --test tests/test_cpim_data.mjs
```

### Consultation en ligne

Le portfolio est publié sur GitHub Pages depuis la branche `main`, à la
racine du dépôt. Le fichier `.nojekyll` permet de servir les fichiers
statiques sans traitement Jekyll. Les pages et le JSON sont accessibles
en HTTPS :

- [Page d’accueil](https://cdnia.github.io/)
- [Étude de cas](https://cdnia.github.io/projects/child_protection_information_management/index.html)
- [Fichier JSON](https://cdnia.github.io/assets/data/cpim_demo.json)

Le navigateur charge le fichier JSON versionné, applique les contrôles du
contrat v1 et calcule les indicateurs comme en consultation locale. Le
générateur Python est exécuté séparément ; GitHub Pages ne l’exécute pas
lors de la consultation du site.

Le 19 décembre 2026, le déploiement du commit `ef13eba` a été suivi d’une
vérification en ligne des deux pages, de la provenance de l’accueil et
des trois filtres du tableau de bord. Les valeurs observées correspondent
aux résultats de référence de la section 5. Cette vérification ne change
ni le format du contrat, ni les données de référence.

Le site ne traite aucune donnée personnelle réelle et n'effectue pas de
consolidation Python en temps réel.

## 8. Sources de référence

Version Python de référence :
[`73ef337`](https://github.com/cdnia/child_protection_information_management/commit/73ef3373c8e0949d6e09c0c1e02688eb819ebb08).

- [Code de consolidation](https://github.com/cdnia/child_protection_information_management/blob/73ef3373c8e0949d6e09c0c1e02688eb819ebb08/src/child_protection_information_management/consolidation.py)
- [Code d'export CSV](https://github.com/cdnia/child_protection_information_management/blob/73ef3373c8e0949d6e09c0c1e02688eb819ebb08/src/child_protection_information_management/csv_export.py)
- [Documentation du moteur](https://github.com/cdnia/child_protection_information_management/blob/73ef3373c8e0949d6e09c0c1e02688eb819ebb08/README.md)

L'export doit pouvoir être régénéré à partir du dépôt Python de référence,
sans dépendre d'un fichier temporaire issu d'une exécution précédente.
