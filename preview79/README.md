# Preview 79 · Bobigny

Version 4.12.3, code Android 93. Le cas signalé à Bobigny a été rejoué sans publier l’adresse. Le géocodeur IGN renvoie une adresse au numéro et le code 93008. La recherche et la fusion de la Preview 78 n’ont renvoyé aucune collecte. Avec les mêmes réponses réseau sous Node et les nouvelles règles, six catégories sont affichées. Deux synchronisations successives ne les dupliquent pas.

La [carte originale d’Est Ensemble](https://www.est-ensemble.fr/sites/default/files/est_ensemble_cartecollecte_a4_bobigny_bd.pdf) est référencée sur la [page déchets](https://www.est-ensemble.fr/dechets). Les quatre pages sont traitées dans l’ordre des ordures et emballages, des déchets alimentaires, du verre, puis des végétaux. Les encombrants sont communaux. Les horaires du plan sont projetés du 25 mars au 31 décembre 2026. Pour les règles hebdomadaires, les jours fériés sont omis en l’absence de consigne explicite. Les calendriers du verre et des végétaux suivent les semaines et dates publiées. Aucune extrapolation en 2027.

Le contour communal IGN a été rapproché de la limite en pointillé de la première page par ajustement affine. L’écart médian est d’environ 2,2 m et le 90e centile d’environ 8,6 m sur les points de contour. Cette mesure ne garantit pas la précision à l’intérieur de la commune. Le moteur teste neuf positions autour du point et ne conserve que les jours communs aux secteurs candidats. Ces dates portent le statut estimé, sans rappel automatique. La collecte réelle selon l’immeuble et les reports n’ont pas été confirmés par Montri. Le moteur n’enregistre aucune adresse particulière dans le code.

## Reproduction du correctif

Dans une copie de travail privée de la [Preview 78](../preview78/README.md), utiliser Python 3 avec PyMuPDF et NumPy. Le script extract.py télécharge le PDF et vérifie son empreinte avant de créer sectors.json dans le répertoire courant. Exécuter les commandes suivantes depuis le dossier preview79 du dépôt, avec une copie vierge des sources Preview 78 comme destination. La version livrée inclut déjà les secteurs. Aucune opération sur le téléphone n’est requise.

```sh
python3 extract.py
python3 -c "from edit import update,Path; update(Path('/chemin/vers/copie-privee-78'),Path('.'))"
```

Lancement des tests dans le projet Expo avec npm test. 181 réussites, aucun échec. La comparaison de la méthode lookup suivie de merge utilise le résultat IGN et les réponses des services de données, sans test de l’interface sur un téléphone. La couverture des autres communes ne change pas.
