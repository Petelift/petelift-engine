# One-time setup

## 1. Blender
Install from https://www.blender.org/download/. Check it sees your GPU:
```
blender -b -P blender\check_setup.py
```
Expect a line like `GPU HIP ['AMD Radeon RX 9060 XT']`.

## 2. Coach Pete's 3D model
1. Go to https://www.meshy.ai and choose **Image to 3D**.
2. Upload the full-body Coach Pete render (front view, plain background works best).
3. Settings: **A-pose or T-pose** (arms away from the body, needed for rigging), textures on, default polycount.
4. Check the face, hands and sneakers in the preview; regenerate if anything looks melted.
5. **Download → FBX** into Downloads. Do not use Meshy's auto-rig.

Alternative: https://www.tripo3d.ai, or a local image-to-3D model in ComfyUI.

## 3. Rig and animations (Mixamo, free with an Adobe account)
1. https://www.mixamo.com → **Upload Character** → pick the FBX.
2. Place the markers: chin, wrists, elbows, knees, groin. Skeleton LOD: standard.
3. Download the rigged character: **FBX Binary, With Skin, T-pose**.
4. For each motion (Air Squat / Barbell Squat, Bicep Curl, Overhead Press, Deadlift, Talking, Idle):
   search it, tick **In Place** where offered, and download **FBX, Without Skin**, 30 fps.
5. Put the files in `assets\coach-pete\` (rigged character) and `assets\coach-pete\anims\`.

## 4. Job runner (optional, lets an agent render while you're away)
Copy `runner\petelift-runner.ps1` into the folder that holds `jobs\`, then:
```
powershell -ExecutionPolicy Bypass -File petelift-runner.ps1
```
It runs only `blender <script>.py` from `petelift-engine\blender\` (plus the old animation-engine commands).
