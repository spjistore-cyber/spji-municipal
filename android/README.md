# SPJI City Assistant 4.19.1 · sources · pilote Goussainville

[APK public antérieur 4.18.0](https://raw.githubusercontent.com/spjistore-cyber/spji-municipal/spji/android-collecte/android/SPJI.apk) · [AAB antérieur 4.18.0](https://raw.githubusercontent.com/spjistore-cyber/spji-municipal/spji/android-collecte/android/SPJI-unsigned.aab) · [Bilan des essais](ESSAIS.md) · [Préparation Google Play](PUBLICATION.md)

Android 8 minimum, cible API 36, paquet com.spji.cityassistant, versionCode 41901.
Client Java avec interface locale WebView et moteur Python. La version 4.15.2 réutilise le visuel et les ressources de la Preview 64. Le client Android livré est distinct du projet Expo privé. Les achats sont désactivés.

[Capture Android 9](preuves/accueil15.png) · [Contrôles 4.15.2](preuves/tests15.txt)

## Nouveautés de la 4.14
Dans Adresse, enregistrer une adresse choisie parmi les favoris, puis rechercher un autre logement. Jusqu’à 20 favoris locaux peuvent être conservés. Une sélection active pilote le calendrier et le widget. Retirer un favori ne supprime pas la sélection active. Dans Agenda, choisir le mois et exporter les événements vers un fichier iCalendar. Les dates par secteur restent des estimations. Un export est un instantané sans abonnement et sans adresse. Les couleurs personnalisées et le compteur du widget suivent le prochain événement daté. Les rappels système restent limités aux végétaux.

## Installation Windows
Depuis le dossier de téléchargement, en PowerShell avec le téléphone autorisé pour le débogage USB

```powershell
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
& $adb devices
& $adb install -r .\SPJI.apk
& $adb shell am start -W -n com.spji.cityassistant/.Main
```

En cas de signature incompatible, conserver l’application et ses données. Utiliser un autre téléphone ou un émulateur pour le test. Pour une mise à jour en place, il faut la clé du paquet déjà installé et un versionCode supérieur. Vérifier les certificats SHA-256 avec apksigner verify --print-certs. La clé de développement locale reste hors Git, dans le stockage de travail Cloud. Sa conservation à long terme n’est pas garantie. La sauvegarder par un canal privé avant destruction de cet environnement. Ne jamais utiliser cette clé comme clé de publication.

## Parcours
Saisir le numéro et le nom de voie puis toucher la proposition exacte. La page Adresse permet de changer de point. Le plan représente les points BAN autour du numéro, nord en haut. Choisir le 31 décembre 2026 pour observer le passage en janvier. Le 7 janvier 2027, le compteur végétaux indique Jour J. Les réglages permettent de modifier les couleurs, de supprimer les données locales et d’activer les rappels des végétaux. Le stationnement décrit une quinzaine théorique, sans certifier la rue. Les panneaux et arrêtés priment.

## Construire
Sous Linux, Java 21, Eclipse ECJ 3.38, Android Build Tools 35, android.jar API 36, Python 3.12, bundletool-all 1.18.2, unzip et zip. Installer les dépendances de municipal-server/requirements.txt. Définir BT (répertoire des outils), ECJ et JAR (chemins absolus vers les jars), KEY (fichier de développement PKCS12 absolu hors dépôt). Définir BUNDLETOOL avec le chemin absolu du jar et fournir le fichier KEY.pass à côté de la clé. Le script refuse de générer une autre clé si ces fichiers manquent. La clé de développement utilisée pour les APK livrés reste hors dépôt. Une autre clé ne permettrait pas de mettre à jour ces APK. Incrémenter le manifeste. Ne pas fournir une clé de production à ce script.

```sh
(cd municipal-server && python -m unittest discover -v && python monitor.py)
cd android
./build.sh
python verify_build.py
# Playwright Python avec Chromium sous /usr/bin/chromium
python test_ui.py
```

Le script produit un APK de développement et un AAB non signé. verify_build.py contrôle le certificat de test attendu, le code DEX, les données embarquées, le HTML, les archives, le paquet, les versions et la cible API. Pour une future livraison Play, confirmer la clé d’envoi et le dernier versionCode du compte. Signer une copie de l’AAB dans l’environnement de publication protégé, vérifier la signature avec jarsigner et tester sur piste interne. Ne jamais téléverser ce bundle non signé comme version finale.

## Maintenance du moteur
Le workflow municipal.yml existant charge la BAN, exécute les tests et exporte les fichiers statiques. Son calendrier planifié s’exécute sur la branche par défaut. Le code serveur est intégré dans main au commit c197787. Le client reste sur la branche de test. Vérifier les droits GitHub Pages et le déploiement avant de compter sur les actualisations planifiées. Les calculs CPU et OCR restent côté serveur ou CI.

Le flux /95280.json (schéma 2) fournit, par point, le libellé, les indices ordures et tri dans weekly, l’indice encombrants dans bulky, la longitude et la latitude. -1 indique une affectation non résolue. green est communal. Le client embarque un instantané issu du même moteur. Au lancement puis toutes les six heures en activité, il essaie Pages puis la copie compressée GitHub. HTTPS, empreinte SHA-256, taille, dates et schéma sont contrôlés. L’empreinte sur le même hébergeur ne remplace pas une signature indépendante. L’app conserve le dernier flux accepté. Le client accepte une année supplémentaire validée sans recompilation. Les dates 2026 et 2027 restent verrouillées.

Pour renouveler le secours, après validation du flux généré depuis municipal-server avec python export_feed.py ../public-feed, lancer depuis la racine
```sh
python municipal-server/audit_city.py public-feed/95280.json
gzip -n -c public-feed/95280.json > data/95280.json.gz
cp public-feed/95280.sha256 data/
```
Contrôler les différences et synchroniser les deux fichiers dans le même commit.

Le traitement annuel consulte les annonces WordPress du Sigidurs et les publications de son compte Calaméo. Il vérifie la couverture de Goussainville, compare les pages des secteurs et des encombrants par empreinte et lit les colonnes des végétaux. Les dates hebdomadaires prolongent uniquement les règles des cartes reconnues. Une édition incompatible ou une source indisponible interrompt la publication et conserve le dernier déploiement. La dépendance au PDF 2026 pour la géolocalisation et au format 2027 limite la prise en charge des éditions futures.
