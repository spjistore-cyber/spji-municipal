# Recette 4.19.1

[Journal des tests](preuves/tests19.txt) · [Inventaire des publications](preuves/catalogue19.json)

Les binaires présents sur la branche publique restent ceux de la version 4.18.0. Les sources Android 4.19.1 utilisent JobScheduler, avec une période demandée de six heures, une contrainte réseau et la persistance après redémarrage. Android peut retarder le travail. Un arrêt forcé par les paramètres système exige une réouverture. Le processus de test était absent avant le déclenchement forcé de la tâche 419. Le premier essai a montré une incompatibilité de lecture des dates ISO sur Android 9. Après correction, le SHA-256 du cache correspond à celui du serveur de test.

La variante isolée com.spji.jobtest utilise le même SyncJob avec un serveur local via adb reverse et une date de génération avancée pour tester le remplacement. La récupération au lancement a été désactivée sur cette variante. Le contrôle ne mesure ni le délai réel de six heures ni la connexion publique de bout en bout. L’APK normal utilise uniquement HTTPS.

La veille du catalogue WordPress archive les PDF correspondant à Goussainville. Le calendrier 2026 contient un report des encombrants pour le premier secteur. Le lecteur ne prend en charge que les formulations et tableaux explicites reconnus. Une nouvelle carte ne remplace jamais automatiquement des secteurs sans validation. L’édition 2027 provient de la publication numérique Calaméo.

L’adaptateur Preview 64 est séparé du client Android Java. Il conserve les écrans de l’archive privée dans une copie locale Expo. Le test d’export Metro produit le code Hermes, sans assembler un APK React Native.

# Recette 4.18.0

[Widget Android 9](preuves/widget18.png) · [Adresse](preuves/adresse18.png) · [Accueil](preuves/accueil18.png) · [Réglages](preuves/reglages18.png) · [Parking](preuves/parking18.png) · [Tests](preuves/tests18.txt)

Les captures des pages proviennent des ressources de l’APK dans Chromium. Les tuiles OpenStreetMap réelles sont chargées via le banc de test. L’autocomplétion est testée avec un pont Android simulé, puis le service IGN est interrogé séparément. La saisie dans le champ national est transmise à la Géoplateforme après 400 ms dès trois caractères. Une recherche de proximité sur le référentiel local de Goussainville reste disponible sans envoi de texte. La carte transmet à OpenStreetMap les indices des tuiles visibles.

En dehors de Goussainville, consulter le résultat et les services disponibles dans Adresse. Le domicile de collecte, la météo, le widget et le repère communal de l’accueil restent associés à Goussainville.

La [règle municipale](https://www.ville-goussainville.fr/14729-stationnement-et-deplacements.htm) décrit la quinzaine. Le changement de côté suit la plage générale de 20 h 30 à 21 h, sous réserve de dérogations. Le sélecteur manuel est supprimé. La présence d’un avertissement est calculée sur le même nom de voie à 32 m ou moins du tronçon. Les marqueurs cartographiques ne prouvent ni le côté exact ni la validité juridique. Sans marqueur, le repère communal ne confirme pas le droit de stationner.

[Extrait des voies](streets.js) © contributeurs OpenStreetMap, [ODbL 1.0](https://www.openstreetmap.org/copyright). Sept tronçons dans le périmètre 2.452,49.025 à 2.465,49.035, avec restrictions ou aménagements sur trois voies. Ce relevé embarqué est partiel et ne recense pas tous les arrêtés temporaires. Le widget reçoit sa situation à la mise à jour des données locales et demande une actualisation toutes les 30 minutes, sous réserve des délais Android.

# Recette 4.17.0

[Calendrier](preuves/calendrier17.png) · [Accueil et stationnement](preuves/parking17.png) · [Résultats](preuves/tests17.txt)

Captures Chromium sur les ressources de l’APK. Le thème sombre est activé pour les nouvelles installations. Le choix précédent reste prioritaire. Modifier les couvercles dans Réglages, puis ouvrir Agenda. Les voitures indiquent les dates générales de changement en cas d’alternance semi-mensuelle. Le calcul utilise le fuseau de Paris et la plage générale de 20 h 30 à 21 h, sous réserve de dispositions locales. Il ne valide ni une rue ni un emplacement. La déclaration d’une restriction est temporaire, liée à l’adresse et à la journée.

Dans Adresse, choisir Autre commune, puis sélectionner un résultat IGN. Le client rapproche les lignes publiées du flux municipal par code INSEE, voie et numéro si requis. Le flux général consulté pendant les tests était vide. Le flux distinct de Goussainville reste embarqué. Lors de la vérification, son empreinte sur Pages renvoyait HTTP 404.

Pour Nantes, les jeux de données ouverts de Nantes Métropole sont téléchargés indépendamment du flux général. Les jours habituels sont affichés pour les voies sans ambiguïté et sans observation particulière. Les reports ne sont pas calculés. La zone estimée au numéro ne constitue pas un droit de stationner. Ces résultats restent dans la recherche. Les exemples ci-dessous ont été vérifiés avec les exports réels et une réponse IGN, sans test de bout en bout du réseau sur téléphone physique.

- [Jours de collecte](https://data.nantesmetropole.fr/explore/dataset/244400404_jours-collectes-dechets-nantes/)
- [Zones de stationnement](https://data.nantesmetropole.fr/explore/dataset/244400404_stationnement-nantes-zones/)

# Recette 4.16.0

[Tests et empreintes des fichiers](preuves/tests16.txt)

Dans les préférences, activer la météo communale pour afficher un conseil à Goussainville. La pluie, le vent, la température et le gel sont évalués à partir de MET Norway. La priorité est donnée au vent fort. La météo est facultative.

Dans Stationnement, la rue reste non vérifiée. Le calcul indicatif de quinzaine dépend du panneau déclaré sur le tronçon et de la parité du numéro. Cette déclaration est effacée à la réouverture. Aucun droit de stationner ni rappel de déplacement automatique ne découle de ce calcul.

Dans Adresse, ouvrir Autre commune. Le bouton de recherche transmet uniquement la requête saisie au service de géocodage IGN. Les résultats restent distincts du domicile. À La Réunion, les 24 communes sont orientées vers leur intercommunalité. Les calendriers et arrêtés par tronçon ne sont pas intégrés pour ces communes. Les autres résultats hors Goussainville renvoient vers l’annuaire administratif. Les tests de navigation utilisent des réponses simulées. Les services IGN et MET Norway ont aussi été interrogés séparément.

# Recette 4.15.2 · Goussainville

[Journal des tests](preuves/tests15.txt) · [Capture sur émulateur](preuves/accueil15.png)

31 tests Python réussis. Lecture réelle du calendrier 2027 et comparaison avec les dates embarquées. Test simulé du passage à 2028 dans Chromium avec les fichiers de l’APK. Aucune date simulée livrée. L’installation Android 9 a réussi. Le lancement à froid a dépassé le délai ADB puis Android a affiché l’activité en 30,763 secondes sur émulateur logiciel. Le rappel des végétaux est enregistré. La couverture des secteurs reste estimative.

APK de développement, AAB non signé. Le déploiement Pages du nouveau flux reste à confirmer. Les observations ci-dessous concernent la version précédente.

# Recette 4.14-rc2 · Goussainville

**Décision : poursuivre les essais privés.** Le nom rc2 identifie une compilation candidate pour les tests. La publication commerciale reste bloquée.

- [28 tests Python](preuves/tests14.txt) et [comparaison des cartes](preuves/cartes14.txt).
- [Vérification du bundle et de la signature](preuves/verification14.txt) et [journal Android](preuves/android14.txt).
- Mise à jour Android 9 x86 de la 4.13-test4 via 41401 puis 41402, adresse et alarme conservées, lancement de la 41402 en 5,985 secondes sur émulateur logiciel. Certificat de développement identique. Le rapprochement des archives vérifie le DEX, le HTML et les données embarquées. Bundletool 1.18.2 a validé le bundle non signé et généré un APK universel distinct, signé et vérifié avec la clé de test. L’installation testée utilise l’APK autonome.
- [Widget réellement installé sur le lanceur Android 9](preuves/widget14.png) au format 2 × 2. Le compteur jaune affiche J−3 pour le tri du 15 décembre et le statut « Estimation ». La remise en place après redémarrage reste à tester.
- Saisie de « 3bis louis » avec la première suggestion accessible en petit écran. Après sélection, mercredi pour les ordures, mardi pour le tri, compteur jaune J−3 au 12 décembre 2026. Vérification des favoris, du retour à la première adresse, des dates et du rejet des données mal formées dans Chromium sur les ressources de l’APK.
- Export Android via le sélecteur système vers Téléchargements. Le fichier de décembre 2026 relu avec ADB mesure 3 041 octets. Douze identifiants uniques pour cinq jours de tri, cinq jours d’ordures, une collecte de végétaux et une d’encombrants. Aucun libellé de voie dans le fichier. L’import par les applications calendrier tierces reste à vérifier.
- Les contrôles serveur refusent les flux de plus de six heures avant publication, les coordonnées aberrantes, les doublons, les séries tronquées et les chutes de couverture. Le serveur n’accepte plus une copie BAN de secours de plus de sept jours. Cette politique de publication n’empêche pas de conserver un calendrier valide hors ligne sur Android.
- Sur les images officielles 2027 rendues en 1 131 × 1 600, les secteurs des 3 035 points comparables en page 8 et des 4 462 points en page 6 concordent avec les affectations 2026. Les autres points ne sont pas validés par cet essai. Les projections sont communes aux deux éditions, donc ce test ne mesure pas l’exactitude indépendante. Le script compare_editions.py attend le JSON et un dossier avec les rendus p8.png et p6.png. Les reproductions des cartes ne sont pas redistribuées.
- Restent ouverts : validation terrain des secteurs, application des arrêtés par portion de rue, intégration complète des calendriers futurs, batterie et redémarrage, tests sur appareil récent ARM64, droits sur les ressources d’origine, licences, conformité, clé d’envoi, intégration Billing et piste Play. Aucun achat simulé ou réel.

## Historique de la version 4.13-test4

# Recette · Goussainville · décembre 2026

**Décision : pilote uniquement.** Aucune couverture nationale annoncée.

## Mesures
[Résultats Python](preuves/tests.txt) · [Détail géographique](preuves/geographie.txt) · [ADB et APK 41303](preuves/android.txt) · [Accueil Android](preuves/accueil.png) · [Réglages](preuves/reglages.png)

Toutes les adresses de la commune sont chargées depuis la Base Adresse Nationale. Sur les cartes des rues, chaque couleur est comparée aux pixels du tracé dans un rayon limité. Rejet si le premier tracé est trop loin, si un second est plausible ou si le voisinage immédiat de la même voie contredit une attribution isolée. Les coefficients affines sont propres à cette édition. Ce contrôle n’exclut pas les erreurs systématiques de projection ou les différences selon le logement.

| Échantillon BAN stratifié par grille | Ordures | Tri | Deux flux |
|---|---:|---:|---:|
| 10 | 8 | 10 | 8 |
| 30 | 23 | 29 | 23 |
| 100 | 82 | 96 | 82 |
| 7 832 | 5 708 | 6 947 | 5 413 |

Les échantillons sont imbriqués. Couverture de 72,88 % et 88,70 %, soit 27,12 % et 11,30 % non attribués. Les deux flux sont disponibles pour 69,11 % des points. La carte encombrants 2026 donne 6 806 attributions. Aucun taux d’exactitude indépendant ne peut être extrapolé.

| Cas demandé | Ordures estimées | Tri estimé |
|---|---|---|
| 34 avenue Gambetta | mercredi | mardi |
| 3 bis rue Louis Blanc | mercredi | mardi |
| 112 boulevard Paul Vaillant Couturier | lundi | mercredi |
| 27 rue Greta Garbo | vendredi | lundi |
| 3 rue Lazare Carnot | mercredi | mardi |
| 35 rue Eugénie | mercredi | mardi |
| 7 rue de Varennes | mercredi | mardi |
| 42 avenue Diderot | indéterminé | mercredi |
| 10 rue Charles Delescluze | indéterminé | mercredi |
| 23 rue Eugène Gathé | vendredi | lundi |
| 10 rue des Fauvettes | lundi | mercredi |
| 18 rue Paul Painlevé | lundi | mercredi |

Les deux premières lignes concordent avec les observations fournies par le propriétaire. Les dix suivantes restent à confirmer. Les références ne sont pas incluses comme règles dans le moteur. Pour reproduire les calculs, décompresser data/95280.json.gz et donner le chemin du JSON à municipal-server/audit_city.py.

## Sources et intégration
Les fonds 2026 et 2027 ont donné 2 765 correspondances SIFT sur 2 807 pour les ordures et 2 895 sur 2 935 pour le tri. Ce contrôle porte sur les cartes, pas sur l’exactitude des numéros. Les calendriers mensuels proviennent de la lecture des tableaux officiels. Le report au 9 janvier 2026 concerne le premier secteur encombrants. Les jours fériés ne sont pas automatiquement décalés. Aucun report non publié n’est inventé.

Test FastAPI avec le PDF officiel, la BAN et le client local, réponse HTTP 200 et égalité avec le JSON exporté. La copie GitHub compressée a été retéléchargée et son SHA-256 décompressé concorde. GitHub Pages renvoyait 404 pour l’empreinte au moment du test. Le service Render interrogé renvoyait une liste de sources vide. Aucun déploiement Render ni fusion dans main. Sarcelles, 5 792 adresses et 4 pages PDF récupérées, sans attribution validée. Nantes, 20 lignes JSON traitées par l’adaptateur existant, 26 enregistrements produits. Aucun des deux jeux n’est activé dans Android.

## Portée de la validation
Le test Playwright charge les fichiers extraits de l’APK sous Chromium. Il vérifie la saisie avec suffixe et commune, le changement d’année, les cartes de collecte, la date du jour, le mois, le plan BAN, le stockage après rechargement, la largeur 360 px, une adresse inconnue et la bascule après le 29 février 2028. Ces tests sont distincts des vérifications sur l’émulateur x86 Android 9. Sur cet émulateur logiciel, certaines captures ont été noires ou corrompues. Les captures lisibles ont permis de vérifier l’accueil et les réglages. Sur 41304, la saisie partielle « 34 gamb », la suggestion et la sélection ont été vérifiées sur l’émulateur. Le clavier masquait la suggestion à 480 × 854 pixels. Après fermeture du clavier, l’écran affichait mercredi pour les ordures, mardi pour le tri, le compteur jaune J−3 et la date du 15 décembre 2026 pour la consultation du 12 décembre. Sur Chromium Cloud, 100 recherches (indices 0, 70, …, 6930) avec mise à jour du DOM ont pris 5,54 ms en moyenne par appel, sans mesurer le rendu physique ni les délais du clavier. Aucun essai physique ARM64, TalkBack, redémarrage complet après installation, désactivation réseau réelle, achat ni test de charge.

La météo est une prévision de l’heure par MET Norway, facultative. L’API a répondu pendant les tests réseau. Affichage sur appareil non confirmé. La page Parking montre les quinzaines indicatives de la commune et renvoie aux sources. Pas de preuve d’autorisation par voie, de moteur d’arrêtés, d’heure fiable de bascule ni de notifications de stationnement. Le plan représente les points d’adresse autour du numéro, sans fond routier. Aucun rappel basé sur un secteur estimé. Widget végétaux simple uniquement, fournisseur détecté, ajout au lanceur non testé. Les réglages de couleur s’appliquent aux cartes et au calendrier, pas à tout le widget. Aucun service Premium, facturation ou AAB de production.

Prochaines priorités avant vente : contrôle indépendant à l’adresse et gestion des exceptions, essais ARM64 et notifications en veille, reprise des composants Expo et des visuels d’origine, validation du stationnement par voie, widgets complets, conformité des licences et tests Play.

## APK livré 4.13-test4 · versionCode 41304
[Journal de compilation, mise à jour et rappels](preuves/test4.txt). La notification de test a été enregistrée par Android avec la version 41303. Le passage à 41304 par adb install -r a réussi et conservé le réglage. Android a affiché l’activité en 6,968 s sur l’émulateur sans KVM. Une seule alarme végétaux est présente pour le 6 janvier 2027 à 19 h, heure de Paris. La fenêtre constatée après correction est de 10 minutes. La réception à cette échéance future et le fonctionnement en veille profonde ne sont pas prouvés.

SHA-256 de SPJI.apk
`27f8db8181ec8c662dda982499f589dcd5a7a718fced75cc538508938d9860ce`
