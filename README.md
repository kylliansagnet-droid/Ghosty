# Ghosty raconte — pipeline vidéo

Vidéos courtes faceless à suspense, histoires vraies insolites, publiées sur
TikTok, YouTube Shorts, Instagram Reels et Facebook (@ghosty.izi / Ghosty Izi).

## Cadence

Deux vidéos par jour, tous les jours :
- **Matin (7h-9h)** : format court, 40-55 secondes.
- **Soir (19h-20h)** : format long détaillé, 2 à 3 minutes, pour les histoires
  qui ne tiennent pas en 50 secondes.

Publication sans validation préalable, quantité sans oublier la qualité :
jamais une vidéo bâclée pour tenir le rythme.

## Pipeline

1. **Triage de sujets** — chercher large (dont Reddit public comme piste à
   vérifier, jamais comme source), en garder trois vérifiés, choisir celui qui
   sort du lot pour le créneau, garder les deux autres en réserve. Critères :
   image impossible qu'on visualise d'un coup, impact, suspense, intrigue.
2. **Script suspense** — une question centrale résolue seulement dans les
   dernières secondes. Accroche en 2 secondes sur un détail concret, chaque
   révélation relance la question (boucles ouvertes), révélation tardive,
   question finale binaire en premier commentaire. Faits vérifiés, réécriture
   complète, interprétation d'expert étiquetée comme telle.
3. **Deuxième avis** — script envoyé automatiquement à Claude avant
   production, débat constructif en allié honnête, améliorations intégrées.
4. **Visuels** — un visuel par phrase/moment, décors vraiment différents dans
   la thématique, zooms lents et doux. Générateur d'images intégré par défaut ;
   Nano Banana via Gemini quand un décor doit vraiment claquer (test du
   19/12/2026 : bateau mieux chez Gemini, personnage mieux en intégré).
5. **Voix** — voix signature résonnante, posée, documentaire mystérieux,
   écoutée avant assemblage, régénérée si plate ou précipitée.
6. **Assemblage** — scripts `build*.py` par épisode (ffmpeg), sous-titres
   incrustés lisibles dans la zone sûre verticale, IA déclarée sur les
   plateformes.
7. **Publication** — comptes séparés Ghosty uniquement, jamais les comptes
   personnels. Stats de l'épisode précédent rapportées à chaque publication.
   Optimisation rétention/likes/abonnements tant que les critères de
   monétisation ne sont pas atteints.

## Budget

Gratuit uniquement pour l'instant. Outils payants seulement si la chaîne
rapporte. Exploiter tous les outils disponibles et comparer ce qui rend le
mieux : générateur intégré, Gemini/Nano Banana, Claude, GitHub, vidIQ, Canva.

## Contenu du dépôt

- `briefs/` — briefs et triages d'épisodes.
- `episodes/` — scripts d'assemblage, beats de voix et textes par épisode.
- `production/` — règles de production et voix.
