# CDNIA — Portfolio technique

Portfolio personnel consacré aux projets en **génie logiciel**, **ingénierie des données**, **visualisation**, **SIG/GIS** et **systèmes informatiques**.

L'objectif est de présenter des réalisations vérifiables : aperçu visuel, décisions techniques, code source, tests et limites.

> **État :** développement en cours. La publication GitHub Pages est volontairement suspendue ; le dépôt de code reste public.

## Projet principal — Child Protection Information Management

Prototype Python de gestion de rapports mensuels sur des **données entièrement synthétiques**. Il valide les référentiels, les rapports, les soumissions et leurs observations, sélectionne la dernière révision approuvée de chaque rapport, puis consolide les observations retenues et exporte les résultats en CSV.

- [Étude de cas visuelle (source HTML)](projects/child_protection_information_management/index.html)
- [Moteur Python et documentation](https://github.com/cdnia/child_protection_information_management)
- [Version de référence du moteur : `73ef337`](https://github.com/cdnia/child_protection_information_management/commit/73ef3373c8e0949d6e09c0c1e02688eb819ebb08)
- [Contrat de données v1](docs/portfolio_data_contract.md)
- [Instantané JSON versionné](assets/data/cpim_demo.json)

Les résultats numériques de l'accueil et du résumé de l'étude de cas sont calculés à partir de l'instantané JSON généré par le moteur Python et son outil de conversion. Les exemples de règles métier de l'étude de cas illustrent le scénario de référence : ils ne sont pas recalculés depuis le JSON consolidé.

### Scénario de démonstration

Période de reporting : mars 2025. Les zones et partenaires sont fictifs.

| Activité | Participations | Séances | Lignes consolidées | Zone A | Zone B | Zone C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Toutes | 652 | 28 | 12 | 295 | 225 | 132 |
| Sensibilisation | 500 | 18 | 6 | 220 | 180 | 100 |
| Soutien psychosocial | 152 | 10 | 6 | 75 | 45 | 32 |

Les valeurs par zone représentent les participations. Le nombre de participations ne correspond pas nécessairement au nombre de personnes distinctes. Chaque ligne consolidée correspond à une combinaison `(période, zone, activité, indicateur)`. L'échelle du graphique est commune aux trois filtres (0 à 300 pour ce scénario).

## Architecture et fonctionnalités

```text
8 fichiers CSV synthétiques (dépôt Python)
    -> validation et sélection des révisions approuvées
    -> consolidation et export CSV
    -> génération et validation du JSON (contrat v1)
    -> chargement HTTP, validation et calculs JavaScript
    -> accueil interactif et résumé de l'étude de cas
```

Le générateur contrôle l'origine, le commit et la propreté du dépôt Python, exécute le moteur depuis un instantané Git temporaire et produit un JSON déterministe. Le navigateur vérifie le contrat avant d'afficher les résultats. En cas de chargement impossible ou de données invalides, les compteurs restent indisponibles et les filtres sont désactivés. La provenance déclarée comprend le dépôt source, le commit et le SHA-256 du CSV ; elle n'est pas une signature cryptographique.

Le site comprend une navigation responsive, un graphique filtrable, une étude de cas avec des illustrations de règles métier et des cartes de projets envisagés. Ces derniers ne sont pas présentés comme des réalisations achevées.

## Technologies et structure

HTML, CSS et JavaScript natifs (modules ES), sans framework ni dépendance tierce nécessaire à la consultation. Le générateur utilise Python 3.13, sa bibliothèque standard et Git. Les tests utilisent `unittest` et `node:test`.

```text
cdnia.github.io/
├── README.md
├── index.html
├── assets/
│   ├── css/
│   │   ├── site.css
│   │   └── cpim-data.css
│   ├── data/
│   │   └── cpim_demo.json
│   └── js/
│       ├── cpim-data.mjs
│       └── site.js
├── docs/
│   └── portfolio_data_contract.md
├── projects/
│   └── child_protection_information_management/
│       └── index.html
├── scripts/
│   └── generate_cpim_demo.py
└── tests/
    ├── test_generate_cpim_demo.py
    └── test_cpim_data.mjs
```

## Consultation locale

Le JSON versionné suffit à consulter la démonstration : le dépôt Python et Node.js ne sont pas nécessaires pour cette consultation. Utiliser un navigateur prenant en charge les modules JavaScript et `fetch()`, ainsi qu'un serveur HTTP statique. Par exemple, avec Python 3.13 disponible, depuis la racine du portfolio :

```sh
python3.13 -m http.server 8000 --bind 127.0.0.1
```

Ouvrir `http://127.0.0.1:8000/`. L'ouverture directe via `file://` n'est pas prise en charge. Le serveur est destiné à la consultation locale et n'écoute que sur la boucle locale ; il ne constitue pas un serveur de production. L'arrêter avec `Ctrl+C` après utilisation.

Sur l'accueil, vérifier le statut « Données chargées », les trois filtres et la rubrique « Provenance des données ». Ouvrir « Voir mes projets », puis « Voir le projet » ; le résumé doit afficher les mêmes totaux que le filtre Toutes. Les liens vers la méthode, les sources, les règles métier et le retour aux projets permettent de poursuivre l'exploration.

## Génération et tests

Prérequis pour la génération : Git, Python 3.13 et une copie locale propre du dépôt Python au commit `73ef3373c8e0949d6e09c0c1e02688eb819ebb08`, avec une origine Git conforme au contrat. Utiliser le chemin réel de cette copie à la place du chemin d'exemple. Depuis la racine du portfolio :

```sh
python3.13 -B -S -m unittest discover -s tests -v
python3.13 -B -S scripts/generate_cpim_demo.py --python-repo /chemin/vers/child_protection_information_management
```

Le générateur crée `assets/data/cpim_demo.json` si le fichier est absent, conserve un fichier existant identique et refuse d'écraser un fichier différent. Il n'utilise pas d'ancien CSV temporaire et ne nécessite aucun téléchargement de dépendances. Le [contrat de données](docs/portfolio_data_contract.md) précise les contraintes de validation, les conditions de génération et les limites de provenance.

Pour les tests JavaScript, utiliser Node.js 22.16 ou ultérieur :

```sh
node --test tests/test_cpim_data.mjs
```

Sous Linux, contrôler l'artefact de référence :

```sh
sha256sum assets/data/cpim_demo.json
```

| Artefact | SHA-256 de référence |
| --- | --- |
| CSV consolidé (785 octets) | `6e53899e0e08d1c4ca1952110b7cd05848f4bd2eef3122ec03b48ad8be801ea6` |
| JSON (2 691 octets) | `146ee722f248bca603f1af909355074cba0ea24d08a8b4cbe9dafd2058ca6327` |


### Vérifications réalisées

| Périmètre | Résultat documenté | Date |
| --- | --- | --- |
| Moteur Python, commit `73ef337` | 219 tests Pytest réussis | 1er novembre 2026 |
| Générateur du portfolio | 22 tests `unittest` réussis ; génération réelle et répétée avec empreinte identique (Python 3.13.13) | 15 décembre 2026 |
| Validation, calculs et interface simulée | 19 tests `node:test` réussis (Node.js 26.15.0) | 15 décembre 2026 |
| Interface dans Chrome | Navigation, filtres, provenance, affichage à 320 et 390 px, erreurs réseau et JSON simulées, retour à un état valide | 15 décembre 2026 |
| Reproduction depuis un instantané Git du portfolio (`d80cc52`) | JSON régénéré à l'identique octet par octet ; 41 tests automatisés réussis ; reproduction isolée sur la même machine | 15 décembre 2026 |

Les tests du générateur comprennent des cas d'intégration avec un moteur fictif ; ils sont distincts de la génération exécutée avec le véritable moteur. Les tests JavaScript automatisés n'utilisent pas un navigateur réel. Les vérifications manuelles dans Chrome complètent ces tests, sans constituer un audit exhaustif d'accessibilité, de sécurité ou de compatibilité.

## Publication et limites

GitHub Pages reste volontairement non publié pendant le développement. Le dépôt public permet de consulter les sources, mais l'URL `https://cdnia.github.io/` n'est pas présentée comme une démonstration hébergée disponible. Aucun déploiement ni workflow d'intégration continue n'est fourni dans ce dépôt.

Le portfolio ne consolide pas les données en temps réel, ne traite aucune donnée personnelle réelle et ne fournit ni application métier de production, ni tableau de bord connecté à des données réelles, ni cartographie interactive. Le contrat v1 est limité au scénario synthétique de mars 2025. Les données déclarées et les empreintes ne garantissent pas l'authenticité cryptographique de la source.

Perspectives : élargir les démonstrations, approfondir l'accessibilité et les tests de compatibilité, documenter la reproduction sur un autre environnement et préparer une publication maîtrisée. Les fonctionnalités futures ne sont pas présentées comme réalisées.

## Données et réutilisation

Aucune donnée personnelle réelle d'enfant, de bénéficiaire ou de partenaire n'est utilisée dans la démonstration. Aucune licence de réutilisation n'a encore été publiée pour ce dépôt.
