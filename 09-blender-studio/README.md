# Milo Blender Studio

A reusable, procedural Blender production setup for the Milo Stickman Stories project.

## Goal
Build a reusable full-3D Milo character and render short vertical animation previews. Blender creates the scene and video; GitHub stores source files and can run a CPU render workflow. GitHub itself is not a 3D renderer.

## Current character specification
Based on the user-provided Milo reference image:
- Oversized smooth white spherical head with a black outline.
- Two very large oval eyes with black pupils and expressive black eyebrows.
- Small curved black smile.
- Three distinctive black hair tufts on top of the head.
- Slim black torso and long thin black arms and legs.
- Rounded black hands and oversized rounded black shoes.
- Monochrome black-and-white finish; preserve the silhouette and friendly expression.

The procedural model is a first editable 3D interpretation, not a pixel-perfect reconstruction. Review a rendered still before treating it as the final character model.

## Repository layout
- `blender/create_milo_scene.py`: builds the character, a simple set, camera, lighting, and a short animation.
- `.github/workflows/blender-preview.yml`: manually triggered CPU render; uploads the MP4 as a workflow artifact.
- `09-blender-studio/ANDROID-GUIDE.md`: steps for operating the workflow from an Android phone.

## First preview
The initial workflow renders a short 5-second vertical preview at reduced resolution to keep CPU rendering practical. It is a technical character-motion test, not the finished Episode 001.

## Run locally
Install Blender 4.x with FFmpeg support, then run:
```bash
blender -b --python blender/create_milo_scene.py
```

The script saves `milo_episode001_preview.mp4` in the working directory.

## GitHub Actions
Open Actions → **Milo Blender Preview** → Run workflow. Wait for completion, then download the `milo-blender-preview` artifact from the workflow run page. This requires a GitHub account with Actions enabled.

## Limits and safety
- Standard GitHub-hosted runners use CPU rendering; no dedicated GPU is assumed.
- Render duration depends on scene complexity and runner availability.
- Do not commit passwords, access tokens, or private credentials.
- Do not commit large rendered videos to Git history; download workflow artifacts instead.
