# SPJI City Assistant 4.13-test4 · pilote Goussainville

[Télécharger l’APK de test](https://raw.githubusercontent.com/spjistore-cyber/spji-municipal/spji/android-collecte/android/SPJI.apk) · [Bilan des essais](ESSAIS.md) · [Préparation Google Play](PUBLICATION.md)

Android 8 minimum, cible API 35, paquet com.spji.cityassistant, versionCode 41304.
Client Java avec interface locale WebView et moteur Python. Les archives Expo Preview 50 et 65, les ressources graphiques originales et la clé de publication ne figuraient ni dans les fichiers fournis ni sur la branche principale inspectée. Cette version autonome réutilise le serveur 4.12. Aucun achat.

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
Sous Linux, Java 21, Eclipse ECJ 3.38, Android Build Tools 35, android.jar API 35, Python 3.12, openssl et zip. Installer les dépendances de municipal-server/requirements.txt. Définir BT (répertoire des outils), ECJ et JAR (chemins absolus vers les jars), KEY (fichier de développement PKCS12 absolu hors dépôt). Pour une première compilation sans clé de développement, le script génère la paire KEY et KEY.pass. Réutiliser ces deux fichiers protégés à chaque compilation. Incrémenter le manifeste. Ne pas fournir une clé de production à ce script.

```sh
(cd municipal-server && python -m unittest discover -v && python monitor.py)
cd android
./build.sh
# Playwright Python avec Chromium sous /usr/bin/chromium
python test_ui.py
```

## Maintenance du moteur
Le workflow municipal.yml existant charge la BAN, exécute les tests et exporte les fichiers statiques. Son calendrier planifié s’exécute sur la branche par défaut. La branche de test n’est pas fusionnée. Vérifier les droits GitHub Pages et le déploiement avant de compter sur les actualisations planifiées. Les calculs CPU et OCR restent côté serveur ou CI.

Le flux /95280.json (schéma 2) fournit, par point, le libellé, les indices ordures et tri dans weekly, l’indice encombrants dans bulky, la longitude et la latitude. -1 indique une affectation non résolue. green est communal. Le client embarque un instantané issu du même moteur. Au lancement puis toutes les six heures en activité, il essaie Pages puis la copie compressée GitHub. HTTPS, empreinte SHA-256, taille, dates et schéma sont contrôlés. L’empreinte sur le même hébergeur ne remplace pas une signature indépendante. L’app conserve le dernier flux accepté. Les modifications du calendrier des végétaux nécessitent une nouvelle validation et compilation pour protéger les rappels.

Pour renouveler le secours, après validation du flux généré depuis municipal-server avec python export_feed.py ../public-feed, lancer depuis la racine
```sh
python municipal-server/audit_city.py public-feed/95280.json
gzip -n -c public-feed/95280.json > data/95280.json.gz
cp public-feed/95280.sha256 data/
```
Contrôler les différences et synchroniser les deux fichiers dans le même commit. Le contrôle 2027 compare la publication, la date et le nombre de pages Calaméo, sans détecter un remplacement silencieux à métadonnées identiques. Une nouvelle édition exige de réexaminer les cartes, tableaux, consignes, exceptions et dates de validité avant activation. La carte 2026 est verrouillée par empreinte. Les règles calendaires sont versionnées, l’extraction intégralement autonome de futures éditions reste à réaliser.
