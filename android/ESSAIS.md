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
