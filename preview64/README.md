# Adaptateur pour la Preview 64 privée

Ce répertoire contient uniquement le correctif et ses tests. L’archive originale et le module compilé restent privés. À la racine du dépôt, le script prend en arguments l’archive Preview 64 et le chemin d’un nouveau dossier privé, en dehors du dépôt.

```sh
python preview64/apply.py /chemin/preview64.zip ../spji-prive
cd ../spji-prive
node --test localGoussainville.test.cjs
```

Le script vérifie l’empreinte de l’archive, réutilise ses écrans, adapte la recherche et les secteurs du calendrier, conserve les couleurs choisies et désactive la monétisation du pilote. Le flux de secours est inclus dans la copie et le contrôle périodique est demandé à Expo. Les écrans d’origine et leur logique ne sont pas inclus dans le binaire Java.
