# Ép. 067 — version réaliste Runway (demande de Nazik, 2026-12-11 : « pas convaincue » par la version dessinée)

La version dessinée (commit 5cf1b07) n'est **pas** publiée et ne doit pas l'être : une seule version de ce Short sera mise en ligne.
Même texte (`script_en.json`), même titre « You've Been Brushing Wrong 🪥 », même affiche-promesse, mêmes sources.
**Produit le 2026-12-11** (connecteur Runway reconnecté par Nazik) : 10 images clés `nano-banana-3` 9:16 2K, 8 clips `gen-4.5` 9:16 5 s (dent et crachat refaits une fois : film de fluor qui devenait gélatine, lavabo noyé de mousse), voix Jessica via Runway (eleven_v4, 1.1 + atempo 1.045), ≈ 490 crédits. Identifiants des tâches : `meta_en.json → runway_tasks`.
Seuls les passages propres des clips sont gardés : hook 0–3,4 s, dentifrice 0–2,4 s, dent 0–1,3 s, évier 0–3,8 s, crachat 0–1,6 s, verre qui éclabousse 0–0,8 s (au-delà : formes parasites) ; le reste en images clés avec zoom lent.

## Règles
- Images clés `nano-banana-pro` 9:16 2K (20 crédits), clips `gen-4.5` image → vidéo 9:16 5 s (60 crédits) ; regarder chaque image, planche contact de chaque clip (§ 3 bis de CLAUDE.md, modèle `episodes/035-cookiecutter-shark`).
- **Aucun visage humain** (règle « pas d'UGC IA » du 2026-12-05) : mains, bras, objets, salle de bains, gros plans macro seulement.
- Voix : Jessica (`cgSgspJ2msm6clMCkdW9`, eleven_v4) via Runway si le connecteur revient ; sinon garder Kokoro et le dire.
- Musique : `build/rw/music.mp3` (piste originale, déjà en place).
- Mention IA : « Created with AI tools. Synthetic voice. » dans la description et les légendes ; Nazik coche « contenu modifié ou synthétique » dans Studio et le label IA sur TikTok / Instagram (images réalistes).
- Superpositions gardées de la version dessinée : gros titres, ❌ / ✅, cercle rouge, minuteur 15–20 min, pastille finale, sous-titres mot à mot, écran de fin.
- Budget visé ≈ 340 crédits (8 images clés + 3 clips).

## Plans (fin du bloc de style de chaque prompt : « Photorealistic, cinematic vertical 9:16 shot, bright clean modern bathroom, soft morning light, vivid accents (cyan, coral), glossy reflections, high contrast, shallow depth of field, the subject large and filling the frame. No text, no letters, no logos, no brand names, no human faces (hands and arms are fine). »)

| # | Moment (mots) | Image clé → clip | Superposition |
|---|---|---|---|
| 1 | hook « You've been brushing… wrong » | main tenant une brosse pleine de mousse au-dessus d'un lavabo blanc, l'autre main lève un verre d'eau → **clip** (la brosse frotte, le verre monte) | YOU'RE BRUSHING / WRONG ❌, cercle rouge sur le verre |
| 2 | « It's the last two seconds » | 2e passage du clip 1 (le verre monte hors champ), zoom | THE LAST 2 SECONDS ⏱️ |
| 3 | « Fluoride… toothpaste » | macro : dentifrice pressé sur une brosse, minuscules particules bleues lumineuses | FLUORIDE / CAVITY FIGHTER 💪 |
| 4 | « Left on your teeth… resist the acids… cavities » | rendu macro d'une molaire blanche avec un fin film bleu lumineux, gouttelettes vertes qui rebondissent → **clip** | LEFT ON YOUR TEETH, STRONGER ENAMEL 🛡️, VS ACIDS ; « Simplified illustration » |
| 5 | « one big rinse… dilutes it… down the drain » | vue de haut : eau qui tourbillonne dans la bonde d'un lavabo blanc, emportant mousse et paillettes bleues → **clip** | ONE BIG RINSE 💦, DILUTES IT, DOWN THE DRAIN 🌀 |
| 6 | « dentists say: spit, don't rinse » | mains gantées d'un dentiste (sans visage) tenant miroir dentaire et brosse, cabinet moderne | DENTISTS SAY 🦷, SPIT ✅ / DON'T RINSE ❌ |
| 7 | « Spit out the foam, and leave the rest » | 1er passage du clip 5 (mousse qui tombe dans la vasque), puis molaire du plan 4 qui brille | SPIT OUT THE FOAM, LEAVE THE REST ✨ |
| 8 | « Same for mouthwash… after lunch » | flacon de bain de bouche générique (sans marque) sur le plan de toilette ; puis assiette avec un sandwich à côté du flacon | MOUTHWASH 🧴 NOT RIGHT AFTER ❌ / AFTER LUNCH 🥪 ✅ |
| 9 | « Want to rinse? Wait fifteen to twenty minutes » | verre d'eau posé près du lavabo + minuteur de cuisine blanc | WANT TO RINSE?, WAIT 15 TO 20 MIN ⏳ (minuteur animé) |
| 10 | « Spit. Don't rinse. Send this… » | retour à l'image 1 (boucle), verre barré ❌, ✅ | SPIT ✅ / DON'T RINSE ❌ + SEND THIS TO SOMEONE WHO RINSES 👉 |

Un nouveau cadrage (coupe, passage de clip ou zoom marqué) au moins toutes les ~2 s.
Affiche : image 1 + « YOU'RE BRUSHING WRONG ❌ » + bandeau « THE LAST 2 SECONDS ⏱️ ».
