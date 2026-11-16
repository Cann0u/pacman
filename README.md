# pacman
the pacman project from 42 cursus 

🔴 Bloquants qu’il reste
- Commentaires de config : # et // font rejeter toute la config, et le jeu retombe sur les défauts. C’est le point le plus important, car la config sera changée pendant la défense.
- Dossier de gestion de projet : il n’existe pas.
- Packaging et déploiement itch.io/Steam : rien n’est fait, et le .gitignore contient toujours *.spec.

🟠 Non-conformités fonctionnelles qu’il reste

Config

level_max_time : 30 devient 90 sans message (le=10 dans le parser).
Les valeurs invalides sont remplacées sans aucun message.
Une seule erreur jette toute la config, et le message est du pydantic brut avec la faute « loding ».
Il n’y a pas de vérification de l’extension .json.

Highscore

Rejouer avec le même nom écrase le meilleur score (5000 puis 10 donne 10).

Écrans

L’écran de fin n’affiche toujours pas le score final, et il n’y a pas de message de félicitations.

Niveaux

Il n’y a que 42 pacgums, alors que le sujet demande « most corridors ».
Leur placement utilise random.randint non seedé (game.py:367).
La génération du labyrinthe n’est pas protégée par un try/except.