# MAISON ROLL — Teaser de lancement (15 s, 9:16)

| Fichier | Rôle |
|---|---|
| `MAISON-ROLL_teaser_2160x3840_4K.mp4` | Master 4K UHD vertical (Reels / TikTok) |
| `MAISON-ROLL_teaser_1080x1920.mp4` | Version Full HD, plus légère (WhatsApp, Stories) |
| `soundtrack.wav` | Bande-son seule (musique + design sonore), calée sur le montage |
| `PROMPTS-VIDEO-IA.md` | Prompts plan par plan pour produire une version **photoréaliste** avec une IA vidéo |
| `animation.html` | Source de l'animation (ouvrir dans Chrome pour la prévisualiser en boucle ; `?t=12` fige l'image à 12 s) |
| `soundtrack.py`, `render.js` | Regénération du son et des vidéos |

## Découpage
| Temps | Scène |
|---|---|
| 0 – 3 s | Fond crème texturé, la spirale se dessine, logo, « *Une nouvelle gourmandise arrive…* » |
| 3 – 7 s | 4 gros plans : crème pistache qui coule, chocolat fondu, praliné noisette, pommes caramélisées |
| 7 – 11 s | La box terracotta et beige s'ouvre : pistache, tiramisu, pomme cannelle, praliné noisette |
| 11 – 15 s | Box + « BIENTÔT CHEZ VOUS ! », « Des cinnamon rolls généreux et gourmands », « Box de 4 ou 6 rolls », « Cotonou – Bénin », puis logo final |

Aucun personnage, aucune adresse, aucun prix. Couleurs : crème `#F4EBDD`, terracotta `#B9583A`, chocolat `#3E2418`, pistache `#9DB86C`.

## ⚠️ Logo
Aucun fichier de logo MAISON ROLL n'était disponible : la vidéo utilise un **logo provisoire typographique** (spirale + « MAISON ROLL » en Cormorant Garamond).
Pour ne pas créer un nouveau logo, **remplacez-le par votre logo officiel** : envoyez le fichier (PNG transparent ou SVG) et il sera intégré dans `drawLogo()` d'`animation.html`, puis la vidéo sera regénérée.

## Regénérer
```bash
python3 soundtrack.py                                    # → soundtrack.wav
node render.js 1 MAISON-ROLL_teaser_1080x1920.mp4        # Full HD
node render.js 2 MAISON-ROLL_teaser_2160x3840_4K.mp4     # 4K
```
Nécessite Node + Playwright (Chromium), Python 3 + NumPy, ffmpeg.
Polices : Cormorant Garamond et Montserrat (licence SIL Open Font), dans `fonts/`.
