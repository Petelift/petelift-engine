---
name: petelift
description: Make PeteLift Shorts (science-based lifting tips with 3D Coach Pete) in Blender on the user's own GPU. Use for /petelift, a new PeteLift episode, rendering Coach Pete, or fixing the PeteLift gym or renders.
---

# PeteLift episodes

Channel: PeteLift (TikTok @petelift101, YouTube @petelift, Facebook page PeteLift). Science-based lifting tips,
45-60 s, 9:16. Host: **Coach Pete**, a Pixar-style 3D coach (spiky black hair, black headband and wristbands,
black tank, grey joggers, black sneakers). Never a stick or bean figure.

## Rules
- Fitness claims must be checked against current sources (search). Say "research suggests" where evidence is mixed.
  No medical advice; no dosing of supplements or drugs.
- Keep the voice timing fixed; picture follows the words.
- Never post anything. The user publishes.
- End every episode with ONE direct question viewers can answer in a word ("Do you train to failure? Yes or no?").
  Comments are the channel's weakest stat.

## Workflow (stop for the user's OK at each WAIT)
1. **Topic + script.** Hook in the first 2 s (a surprising claim or visual), 3-4 short points, the question CTA.
   110-150 words. Mark sources. WAIT.
2. **Voice.** ElevenLabs (connector): one take, a clear natural male voice unless the user named one. Get word
   timings by transcribing the take. Save `voice.mp3` + `words.json` ([{"w","s","e"}]) in `episodes/<slug>/`.
3. **Shot list.** One line per shot: time range (from words.json), what Coach Pete does (idle / talk / squat /
   curl / press / deadlift), camera (wide / medium / close), on-screen text if any. WAIT.
4. **Render.** `blender/gym_scene.py` builds the gym and imports Coach Pete. Render stills first (Eevee, 720),
   check framing, then the full episode. On Windows the user's runner executes jobs: write a one-line `.job` file
   (`blender <script>.py --flag value`, no spaces in arguments) into `Documents\animation-engine\jobs\` and read
   the log in `jobs\done\`.
5. **Review.** One frame per second contact sheet; answer "where does the picture stop matching the words?"
6. **Deliver** the MP4 path, a title, a caption with 5-8 hashtags (#PeteLift first) and the CTA question.
   Suggest a posting slot: one episode per day, not batches.
