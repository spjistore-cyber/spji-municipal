# SPJI City Assistant · Preview 77

Version 4.12.1, code Android 91, identifiant com.spji.cityassistant. Base privée Preview 76, version 4.12.0, code 90. Les APK et AAB historiques du répertoire android ne correspondent pas à cette version.

## Reconstituer les sources privées

Enregistrer [apply.py](./apply.py) dans un nouveau dossier avec le ZIP d’origine. Python 3 suffit. Le script contrôle le SHA-256 du ZIP, télécharge uniquement les quatre modules du commit daac952b4e287e7cba29d56c49e5f0ce3b8f4344 si nécessaire et vérifie leurs empreintes. Aucun fichier privé ne quitte le poste. Utiliser un nom de sortie libre.

```sh
python3 apply.py SPJI-City-Assistant-preview76-source.zip SPJI-Preview77
```

Le dossier SPJI-Preview77 et SPJI-Preview77.zip contiennent les sources. La reproduction indépendante avec téléchargement des modules a été comparée fichier par fichier aux sources testées. Aucune différence.

## Vérifications du 13 décembre 2026

- 164 tests initiaux puis 174 réussis, zéro échec et zéro test ignoré avec npm test. Les dépendances locales Expo 54 étaient déjà présentes. Aucun verrou de dépendances dans le ZIP initial.
- Export Android Expo et Hermes réussi, 1 153 modules, 4 071 412 octets de bytecode. SHA-256 c3c9643c0d17289b2849df6361de5b6a9cf32ff041a673b35e70ef69628909cb.
- La comparaison avec le ZIP d’origine limite les modifications existantes à app.json, package.json, municipal.js, sync.js et CollectionStatusCard.jsx. Le dernier affiche les informations disponibles et ouvre le PDF CIVIS dans le texte existant. Styles, écrans de navigation, widget et moteur de Goussainville inchangés. Aucun contrôle visuel sur appareil pour cette version.
- Préparation Android Expo réussie. Assemblage Gradle non validé, NDK 27.1.12297006 absent et espace disponible inférieur à la taille décompressée du NDK. Aucune nouvelle clé de publication créée. Signature de l’APK fourni non vérifiée.

## Portée réelle

Le référentiel geo.api.gouv.fr consulté contient 34 969 communes, dont les 24 de La Réunion. Pour 98 entrées sans code EPCI, la recherche communale existante reste active. Une intercommunalité est une piste pour découvrir des données. Elle ne prouve ni le service responsable ni un passage. Les contrôles réseau ont été exécutés sous Node avec transport HTTP curl, hors appareil.

| Territoire | Observation |
| --- | --- |
| [Angers Loire Métropole](https://data.angers.fr/explore/dataset/calendrier-tri-et-plus/) | Deux numéros de parités différentes. Pour chacun, 55 dates d’ordures ménagères et 27 de tri, dont trois et deux exceptions publiées. Derniers passages les 28 et 23 décembre 2027 respectivement. Les secteurs sont déterminés par rue, commune, bornes et parité. |
| [Toulouse Métropole](https://data.toulouse-metropole.fr/explore/dataset/dechets-collecte-selective/) | Deux numéros de la même rue. Jours habituels lundi et jeudi pour les ordures, jeudi pour le tri. Aucun événement daté extrapolé. |
| [Nantes](https://data.nantesmetropole.fr/explore/dataset/244400404_stationnement-nantes-zones/) | Deux rues, zones jaune et rouge. Une seule rue avec jours exploitables pour les deux bacs. |
| [Saint-Pierre](https://calendrier.collecte.civis.re/calendriers2026/A12.pdf) | Deux numéros renvoient le secteur A12. Le site sélectionne automatiquement son entrée unique de rue numérotée zéro. Le moteur vérifie l’en-tête du PDF. Le document complet téléchargé pendant le test confirme Saint-Pierre, Casabona, 2026. Aucune extraction automatique des dates dans cette édition. |
| Saint-Denis de La Réunion | CINOR identifiée. Aucun calendrier daté intégré pour l’adresse testée. |

Le parcours lookup puis merge a été contrôlé en direct sur une adresse à Angers, Toulouse et Nantes en isolant les nouvelles sources. Les dates, indications hebdomadaires et zones restent distinctes. Les zones ne déclenchent aucune alternance. Les connecteurs ne garantissent pas la couverture de toutes les rues, les arrêtés temporaires ou tous les reports. Aucun test de synchronisation application fermée pour cette version.

## Données transmises

Le moteur interroge le référentiel national par code INSEE et recherche des catalogues par nom d’intercommunalité. Les services locaux peuvent recevoir le nom de rue à Angers et Nantes, les coordonnées du point à Toulouse ou la voie et la commune à la CIVIS. La sélection du numéro s’effectue localement et le service CIVIS reçoit l’identifiant sélectionné. Les polygones de stationnement sont comparés sur le téléphone. La notice de confidentialité doit tenir compte de ces échanges avant publication.
