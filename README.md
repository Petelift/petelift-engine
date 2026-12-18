# PeteLift Engine

Science-based lifting Shorts with **Coach Pete**, rendered in Blender on your own GPU.

Coach Pete is a Pixar-style 3D character (spiky black hair, black headband and wristbands, black tank,
grey joggers, black sneakers). This repo holds the Blender scripts that build the PeteLift gym, bring Coach Pete
in, frame 9:16 shots and render them locally, plus a job runner so an AI agent can start renders on your PC
while you're away.

## What's here

```
blender/
  check_setup.py   prints Blender version and the GPUs Cycles can use (HIP for AMD)
  gym_scene.py     builds the gym (rack, bench, dumbbells, PETELIFT sign), imports Coach Pete,
                   sets a 9:16 camera and lights, renders a still and saves the .blend
runner/
  petelift-runner.ps1   watches a jobs folder and runs ONLY engine/Blender commands from it
.claude/skills/petelift/SKILL.md   the episode workflow for Claude Code / Claude
docs/setup.md      one-time setup: Blender, Coach Pete model (Meshy), rigging (Mixamo)
```

## Quick start (Windows)

1. Install [Blender](https://www.blender.org/download/) (tested on 5.3.1, AMD RX 9060 XT).
2. Put this repo at `Documents\petelift-engine`.
3. Render the gym:
   ```
   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P blender\gym_scene.py -- --pete auto --engine eevee --res 720
   ```
   `--pete auto` imports the newest `.fbx`/`.glb` from your Downloads and scales it to 1.85 m. Without a model,
   a grey stand-in marks Coach Pete's spot. Output: `renders\gym_test.png` and `scenes\gym_test.blend`.

Options: `--engine eevee|cycles` (Cycles uses HIP on AMD), `--samples N`, `--res 720|1080`, `--name NAME`.

## Status

- [x] Gym set, lighting, 9:16 camera, Eevee render (5.6 s at 720x1280 on an RX 9060 XT)
- [x] GPU job runner
- [ ] Coach Pete model from his reference render (Meshy) and rig (Mixamo)
- [ ] Lift animations: squat, curl, press, deadlift, talking idle
- [ ] Episode pipeline: ElevenLabs voice + word-timed captions + render to MP4
