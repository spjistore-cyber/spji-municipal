# SPJI City Assistant – Preview 78

Version 4.12.2, code Android 92. L’archive commerciale reste privée. Les anciens binaires du dossier android ne correspondent pas à cette application Expo.

## Télécharger et reconstruire

Placer [apply.py](apply.py) avec l’archive Preview 76 d’origine. La commande suivante crée le dossier et le ZIP Preview 78 sur le poste, sans téléverser les sources. Python 3 vérifie les empreintes des fichiers et récupère les modules manquants sur des commits précis.

```sh
python3 apply.py SPJI-City-Assistant-preview76-source.zip SPJI-Preview78
```

Reconstruction vérifiée dans un dossier indépendant. Comparaison récursive identique aux sources testées. Aucun changement de styles ou de navigation par rapport à la Preview 77. Le moteur local de Goussainville reste en place.

## Données en ligne

[Le catalogue](catalogue.json) de 391 octets référence les jeux GPSO et Paris. Il est lu à la demande et mis en cache en mémoire une heure. Une copie de secours est embarquée. Les noms de jeux sont validés et les serveurs sont fixés dans le code. Les géométries restent chez les producteurs. Les requêtes GPSO sont filtrées par code INSEE et le stationnement par point arrondi, puis la correspondance avec la voie et la distance sont vérifiées sur le téléphone. Le catalogue peut évoluer indépendamment de l’APK pour les formats compatibles.

La recherche nationale interroge geo.api.gouv.fr et data.gouv.fr. Les ressources tabulaires publiées par les intercommunalités avec badge de service public passent désormais par le même contrôle du numéro, de la rue et de la commune que celles des villes. Les champs attendus incluent code_insee, rue, numero ou scope, date_collecte et type_bac. Seules les règles de stationnement structurées, datées et applicables à la rue peuvent activer l’alternance. Un jeu de données incompatible ne déclenche aucune consigne.

Le serveur Render historique a renvoyé HTTP 200 et zéro enregistrement pour 92040. Les connecteurs directs GPSO fonctionnent indépendamment de ce flux. Le code de recherche s’exécute encore sur Android. Aucun serveur national complet, import universel des PDF ou service d’astreinte ne sont fournis.

## Vérifications du 13 décembre 2026

[179 tests réussis](tests.txt), aucun échec. Export Expo Android Hermes de 4 080 552 octets, SHA-256 a8604eba946533a9c7f1cdf8b61914adc1a036b70da42600a3972583e60df816. L’augmentation de 9 140 octets concerne le code compilé comparé à la Preview 77.

Le référentiel officiel téléchargé contient 34 969 communes. Le contrôle local du routage avec réponses simulées a parcouru 34 968 codes hors Goussainville, dont 1 265 en Île-de-France et 24 à La Réunion. Pour 34 870, le référentiel contenait un code EPCI. Ces compteurs ne mesurent pas la couverture réelle.

## Essais réseau

Une adresse IGN par commune, requêtes directes depuis Node via curl aux services des collectivités. Aucun essai sur téléphone de la version 78. Les horaires habituels restent indicatifs et ne créent pas de dates fictives.

| Commune | Horaires ordinaires retrouvés | Zone sur la voie testée |
| --- | --- | --- |
| Boulogne-Billancourt | Ordures, tri, encombrants | Payante, moyenne durée |
| Chaville | Ordures, tri, encombrants | Indéterminée |
| Issy-les-Moulineaux | Ordures, tri, encombrants | Payante, moyenne durée |
| Marnes-la-Coquette | Ordures, tri, encombrants, verre | Payante, longue durée |
| Meudon | Ordures, tri, encombrants | Payante, courte durée |
| Sèvres | Ordures, tri, encombrants | Indéterminée |
| Vanves | Ordures, tri, encombrants | Payante, moyenne durée |
| Ville-d’Avray | Ordures, tri, encombrants | Payante, moyenne durée |
| Paris 4e | Non établis | Zone tarifaire 1 |

La source [Cœur de France](https://opendata.cc-coeurdefrance.fr/explore/dataset/calendrier-de-collecte-des-dechets/) a fourni 20 lignes pour 19 communes. Lecture des fréquences pour 18 communes en 2026. Saint-Amand-Montrond est exclue car ses deux zones exigent une correspondance supplémentaire. Le moteur refuse d’en déduire les reports.

Sources principales [GPSO collectes](https://data.seineouest.fr/explore/dataset/secteur-de-la-collecte-menagere/), [GPSO stationnement](https://data.seineouest.fr/explore/dataset/zones-de-stationnement/), [Paris tarifs](https://opendata.paris.fr/explore/dataset/stationnement-sur-voie-publique-zones-tarifaires/).

## Assemblage natif du 13 décembre 2026

Gradle 8.14.3 a terminé assembleRelease et bundleRelease en 34 min 37 s. Sur 486 tâches, 462 ont été exécutées et 24 étaient à jour. Version vérifiée dans l’APK com.spji.cityassistant 4.12.2, code 92, Android minimum 24, cible 36, arm64-v8a exclusivement. Le profil de compilation local utilise le certificat de test Android Debug et les réglages Expo par défaut. Ne pas publier ces binaires sur Google Play. Prévoir une compilation de production avec les réglages de monétisation du propriétaire et sa clé de publication existante.

| Fichier privé | Octets | SHA-256 |
| --- | ---: | --- |
| APK | 41 467 017 | 0e3445eb471f37a503d92a07c23839725c8b6fd5212fbe6e462fb4b60958d620 |
| AAB | 30 491 031 | d4b3d70a86d5997e67ed97ae62218d670c607c6101a0f7eb976654c3b5041f31 |
| ZIP de sources livré | 8 431 854 | 4b676bcec7a4e3020a90432e432eb116f0ff53f95f9281b6444b49c2f985faa7 |

Les empreintes des trois téléchargements locaux ont été comparées à celles des originaux. Contrôles réussis avec apksigner v2, zipalign -P 16, bundletool validate, jarsigner et le contrôle CRC des entrées ZIP. Le certificat de test est auto-signé. Les deux binaires embarquent le même index.android.bundle de 2 742 168 octets contenant les connecteurs Preview 78. L’export Expo autonome mentionné plus haut est une compilation distincte. Aucune installation ni validation sur un téléphone physique, aucune vérification des notifications en arrière-plan sur cette version. Les fichiers sont servis temporairement dans la session privée.
