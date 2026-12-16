# Contrat de données — Child Protection Information Management

**Version du contrat :** 1.  
**État :** générateur et chargement JSON implémentés.

## 1. Objectif et périmètre

Le portfolio doit consommer un instantané JSON généré à partir du CSV consolidé
par le moteur Python, plutôt que des totaux saisis manuellement dans JavaScript.
Le site reste statique ; il ne lance pas Python dans le navigateur.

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

Le CSV consolidé est le résultat de référence du moteur Python. Le JSON est un
artefact dérivé destiné au navigateur. Il ne remplace ni les fichiers sources,
ni la validation Python, ni les règles d'approbation des soumissions.

Emplacement dans `cdnia.github.io` : `assets/data/cpim_demo.json`.
Cet artefact est produit par `scripts/generate_cpim_demo.py`.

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
Le générateur vérifie l'origine Git, le commit de référence et la propreté du
dépôt avant et après l'export. Il exécute le moteur depuis une archive Git
temporaire des sources et des données de ce commit. Une empreinte ou un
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

Une valeur nulle au sens numérique (`0`) est valide. Une ligne manquante, une
valeur JSON `null`, une chaîne numérique, un booléen ou une valeur négative ne
sont pas des équivalents de zéro.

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

Les filtres sont des vues des mêmes lignes, et non des jeux de données séparés :

| Filtre | Sélection |
| --- | --- |
| Toutes | Toutes les lignes |
| Sensibilisation | `activity_code == ACT_COMMUNITY_AWARENESS` |
| Soutien psychosocial | `activity_code == ACT_GROUP_PSYCHOSOCIAL` |

Pour les lignes sélectionnées :

- Participations : somme des `total_value` de `IND_PARTICIPATIONS` uniquement.
- Séances : somme des `total_value` de `IND_SESSIONS_HELD` uniquement.
- Lignes consolidées : nombre de lignes (clés distinctes) retenues, et non nombre de groupes de personnes.
- Barres par zone : somme des participations pour chaque `area_code`.

Les participations ne représentent pas nécessairement des personnes distinctes.
Les séances et les participations ne doivent jamais être additionnées entre elles.
Les libellés français restent dans la présentation du site ; les codes techniques
sont conservés dans les données.

L'échelle des barres reste commune à tous les filtres : maximum des totaux par
zone toutes activités confondues, arrondi à la centaine supérieure, avec un
minimum de 100 pour éviter une division par zéro. Si l'arrondi dépasse la plage
d'entiers sûrs de JavaScript, le jeu de données doit être refusé pour cette vue.
Avec ce scénario, l'échelle est de 0 à 300.

### Résultats de référence

| Filtre | Participations | Séances | Lignes consolidées | Zone A | Zone B | Zone C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Toutes | 652 | 28 | 12 | 295 | 225 | 132 |
| Sensibilisation | 500 | 18 | 6 | 220 | 180 | 100 |
| Soutien psychosocial | 152 | 10 | 6 | 75 | 45 | 32 |

Ces valeurs constituent des attentes de test, pas des valeurs de remplacement
à utiliser en cas d'échec du chargement.

## 6. Exigences de validation et gestion des erreurs

Le générateur contrôle les colonnes CSV, les clés, les types, la période,
les codes, les doublons et la couverture du scénario. Il refuse un CSV
invalide plutôt que de produire des résultats partiels ou de corriger des valeurs
silencieusement. La validation du CSV par le générateur ne remplace pas le
pipeline Python en amont.

Le navigateur vérifie le succès de la réponse HTTP, la validité du JSON
et le respect du contrat v1 avant d'afficher les résultats calculés.
En cas d'erreur, il affiche « Impossible d’afficher les résultats. »,
consigne le diagnostic technique dans la console JavaScript et désactive
les filtres. Aucun ancien total statique ne doit être
présenté comme un résultat fraîchement chargé ; aucune absence ne doit être
transformée en zéro. La provenance affichée reste une déclaration issue de
l'artefact, pas une preuve cryptographique d'authenticité.

Le JSON généré est déterministe : UTF-8 sans BOM, fins de ligne LF, lignes
triées par leur clé, ordre de propriétés stable, indentation de deux espaces et
fin de fichier avec un saut de ligne. Aucun horodatage de génération variable
n'est nécessaire pour v1. La date de reporting est conservée dans les lignes.

## 7. Génération, consultation locale et limites

### Génération

Prérequis : Git, Python 3.13 et une copie locale propre du dépôt Python au
commit de référence, avec `origin` pointant vers le dépôt indiqué dans `source`.
Depuis la racine du portfolio, exécuter (en adaptant le chemin) :

```sh
python3.13 -B -S -m unittest discover -s tests -v
python3.13 -B -S scripts/generate_cpim_demo.py --python-repo /chemin/vers/child_protection_information_management
```

Le générateur utilise uniquement la bibliothèque standard Python et Git. Il
ne télécharge pas de dépendances, ne modifie pas le dépôt source et ne dépend
pas d'un ancien export. Les tests de conversion et d'intégration avec un dépôt
fictif ne remplacent pas la génération avec le moteur de référence.

Un fichier JSON existant identique est conservé. Un fichier différent n'est
pas écrasé : son remplacement nécessite une décision explicite. La provenance
repose sur le dépôt local de confiance et l'interpréteur utilisé ; elle ne
constitue pas une signature cryptographique.

### Consultation locale

Pour la consultation locale avec chargement JSON par
`fetch()`, un serveur HTTP doit servir la racine de `cdnia.github.io`.
Le protocole `file://` n'est pas retenu pour ce mode de consultation.
Par défaut, le serveur doit écouter uniquement sur une interface de boucle
locale, par exemple `127.0.0.1`, sans exposition au réseau local.

Depuis la racine du portfolio, démarrer un serveur local :

```sh
python3.13 -m http.server 8000 --bind 127.0.0.1
```

Ouvrir `http://127.0.0.1:8000/` dans le navigateur. Les résultats numériques
de la page d’accueil et du résumé de l’étude de cas sont calculés à partir
du JSON chargé. Les exemples de règles métier restent des illustrations
fixes du scénario de référence. En cas de chargement impossible ou invalide,
les compteurs restent indisponibles et les filtres sont désactivés.

Les tests du calcul et du contrat côté navigateur utilisent le module
`node:test`, sans dépendance externe (Node.js 22.16 ou ultérieur) :

```sh
node --test tests/test_cpim_data.mjs
```

GitHub Pages reste volontairement non publié. Le site ne traite aucune donnée
réelle et n'effectue pas de consolidation Python en temps réel.

## 8. Sources de référence

Version Python de référence :
[`73ef337`](https://github.com/cdnia/child_protection_information_management/commit/73ef3373c8e0949d6e09c0c1e02688eb819ebb08).

- [Code de consolidation](https://github.com/cdnia/child_protection_information_management/blob/73ef3373c8e0949d6e09c0c1e02688eb819ebb08/src/child_protection_information_management/consolidation.py)
- [Code d'export CSV](https://github.com/cdnia/child_protection_information_management/blob/73ef3373c8e0949d6e09c0c1e02688eb819ebb08/src/child_protection_information_management/csv_export.py)
- [Documentation du moteur](https://github.com/cdnia/child_protection_information_management/blob/73ef3373c8e0949d6e09c0c1e02688eb819ebb08/README.md)

L'export doit pouvoir être régénéré à partir du dépôt Python de référence,
sans dépendre d'un fichier temporaire issu d'une exécution précédente.
