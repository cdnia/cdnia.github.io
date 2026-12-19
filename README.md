# CDNIA — Portfolio technique

Ce dépôt contient les sources de mon portfolio informatique et sa documentation. J’y présente mes projets personnels en développement logiciel, traitement et analyse de données, systèmes d’information géographique (SIG), systèmes et réseaux.

> **État :** portfolio en cours d’enrichissement, publié sur GitHub Pages.

**Site en ligne :** [https://cdnia.github.io/](https://cdnia.github.io/).

## Projet principal — Child Protection Information Management

Programme Python de validation et de consolidation de rapports mensuels sur la protection de l’enfance, réalisé à partir de **données fictives**. Il valide les référentiels, les rapports, les soumissions et leurs observations, sélectionne la dernière révision approuvée de chaque rapport, puis consolide les observations retenues et exporte les résultats en CSV.

- [Présentation du projet en ligne](https://cdnia.github.io/projects/child_protection_information_management/index.html)
- [Source HTML de la page du projet](projects/child_protection_information_management/index.html)
- [Moteur Python et documentation](https://github.com/cdnia/child_protection_information_management)
- [Version de référence du moteur : `73ef337`](https://github.com/cdnia/child_protection_information_management/commit/73ef3373c8e0949d6e09c0c1e02688eb819ebb08)
- [Contrat de données v1](docs/portfolio_data_contract.md)
- [Fichier JSON versionné](assets/data/cpim_demo.json)

Les indicateurs de la page d’accueil et de la page du projet sont calculés à partir du fichier JSON obtenu après conversion du CSV exporté par le programme Python. Les exemples de règles métier de la page du projet sont fixes et ne sont pas recalculés à partir du JSON.

### Scénario de démonstration

Période des rapports : mars 2025. Les zones et partenaires sont fictifs.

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

Le générateur vérifie l’URL du dépôt Git distant, le commit de référence et l’absence de modifications locales (y compris les changements indexés et les fichiers non suivis non ignorés). Il exécute le moteur à partir d’une archive Git temporaire de ce commit et produit un fichier JSON déterministe. Le navigateur vérifie le contrat avant d'afficher les résultats. En cas de chargement impossible ou de données invalides, les compteurs restent indisponibles et les filtres sont désactivés. La provenance déclarée comprend le dépôt source, le commit et le SHA-256 du CSV ; elle n'est pas une signature cryptographique.

Le site comprend une interface adaptée aux différentes tailles d’écran, un graphique avec des filtres par activité, une page de présentation du projet avec des exemples de règles métier et des rubriques consacrées aux projets à venir.

## Technologies et structure

HTML, CSS et JavaScript natifs (modules ES), sans framework ni dépendance tierce nécessaire à la consultation. Le générateur utilise Python 3.13, sa bibliothèque standard et Git. Les tests utilisent `unittest` et `node:test`.

```text
cdnia.github.io/
├── .nojekyll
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

Ouvrir `http://127.0.0.1:8000/`. Les pages doivent être consultées via HTTP ou HTTPS, et non directement depuis le système de fichiers (`file://`). Le serveur est destiné à la consultation locale et n'écoute que sur la boucle locale ; il ne constitue pas un serveur de production. L'arrêter avec `Ctrl+C` après utilisation.

Sur l’accueil, vérifier le statut « Données chargées », les trois filtres et la rubrique « Provenance des données ». Cliquer sur « Voir mes projets », puis sur « Voir le projet ». Les compteurs de la page du projet doivent afficher les mêmes totaux que le filtre « Toutes » de l’accueil.

## Génération et tests

Prérequis pour la génération : Git, Python 3.13 et une copie locale du dépôt Python sans modifications locales ni fichiers non suivis non ignorés, au commit `73ef3373c8e0949d6e09c0c1e02688eb819ebb08`, avec une origine Git conforme au contrat. Utiliser le chemin réel de cette copie à la place du chemin d'exemple. Depuis la racine du portfolio :

```sh
python3.13 -B -S -m unittest discover -s tests -v
python3.13 -B -S scripts/generate_cpim_demo.py --python-repo /chemin/vers/child_protection_information_management
```

Le générateur crée `assets/data/cpim_demo.json` si le fichier est absent, conserve un fichier existant identique et refuse d'écraser un fichier différent. Il n'utilise pas d'ancien CSV temporaire et ne nécessite aucun téléchargement de dépendances. Le [contrat de données](docs/portfolio_data_contract.md) précise les contraintes de validation, les conditions de génération et les limites de provenance.

Pour les tests JavaScript, utiliser Node.js 22.16 ou ultérieur :

```sh
node --test tests/test_cpim_data.mjs
```

Sous Linux, vérifier l’empreinte SHA-256 du fichier JSON :

```sh
sha256sum assets/data/cpim_demo.json
```

| Fichier | SHA-256 de référence |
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
| Révision de l’interface (`ef13eba`) | 22 tests `unittest` réussis (Python 3.13.5), 19 tests `node:test` réussis (Node.js 24.24.0), empreinte JSON inchangée | 19 décembre 2026 |
| Interface locale après révision | Centrage, symétrie, navigation, filtres, provenance, affichages à plusieurs largeurs dont 320 et 390 px validés manuellement | 19 décembre 2026 |
| Site publié (`ef13eba`) | Déploiement GitHub Pages réussi ; les deux pages, les trois filtres, la provenance de l’accueil et la navigation entre les pages sont vérifiés dans Chrome ; colonnes symétriques à une largeur de fenêtre de 1 348 px | 19 décembre 2026 |

Les tests du générateur comprennent des cas d'intégration avec un moteur fictif ; ils sont distincts de la génération exécutée avec le véritable moteur. Les tests JavaScript automatisés n'utilisent pas un navigateur réel. Les vérifications manuelles dans Chrome complètent ces tests, sans constituer un audit exhaustif d'accessibilité, de sécurité ou de compatibilité.

## Publication et limites

Le site est hébergé sur GitHub Pages et accessible publiquement à l’adresse [https://cdnia.github.io/](https://cdnia.github.io/). La publication a été réactivée le 18 décembre 2026.

La source de publication est la branche `main`, à la racine du dépôt (`/ (root)`), selon le mode « Deploy from a branch ». Le fichier vide `.nojekyll` permet de publier les fichiers statiques sans traitement Jekyll. Après un push sur la branche de publication, le workflow GitHub Pages « pages build and deployment » assure le déploiement. Aucun workflow personnalisé d’intégration continue pour exécuter les tests n’est versionné dans ce dépôt.

Le déploiement de la révision [`ef13eba`](https://github.com/cdnia/cdnia.github.io/commit/ef13eba5c86417a1200b7352c958ac1e18f0b499) a réussi le 19 décembre 2026 ([exécution GitHub Actions n° 7](https://github.com/cdnia/cdnia.github.io/actions/runs/50462407432)). Les deux pages ont ensuite été consultées en HTTPS et les données fictives ont été chargées.

GitHub Pages sert uniquement les fichiers statiques : le générateur Python et les tests automatisés ne s’exécutent pas lors de la consultation du site. Le navigateur charge le JSON versionné et calcule les indicateurs en JavaScript. Les vérifications locales restent à effectuer avant chaque publication ; après le push, contrôler le succès du déploiement dans GitHub Actions, puis le chargement des deux pages, des données et des filtres sur le site public.

Le portfolio ne consolide pas les données en temps réel, ne traite aucune donnée personnelle réelle et ne fournit ni application métier de production, ni tableau de bord connecté à des données réelles, ni cartographie interactive. Le contrat v1 est limité au scénario synthétique de mars 2025. Les données déclarées et les empreintes ne garantissent pas l'authenticité cryptographique de la source.

Travaux prévus : ajouter d’autres projets, approfondir les tests d’accessibilité et de compatibilité, vérifier la reproductibilité sur un autre environnement et enrichir progressivement le portfolio publié. Les vérifications à des largeurs de fenêtre réduites ne remplacent pas des essais sur des appareils mobiles physiques.

## Données et réutilisation

Aucune donnée personnelle réelle d'enfant, de bénéficiaire ou de partenaire n'est utilisée dans la démonstration. Aucune licence de réutilisation n'a encore été publiée pour ce dépôt.
