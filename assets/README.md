# Milo Universe — Visual Asset Library

This directory is the canonical home for approved visual assets and working references.

## Folder structure
- `branding/` — logo, profile, cover, brand boards.
- `characters/` — canonical Milo reference and character bibles for Milo, Bimo, Kiko, Luma.
- `locations/milo-house/` — exterior, selected floor-plan concept, room interiors.
- `storyboards/` — episode storyboards and shot reference boards.
- `props-and-effects/` — reusable props, VFX, and environment elements.

## Asset handling rules
1. Store original image files, not only descriptions or links to chat images.
2. Use descriptive filenames and version numbers.
3. Record approval status and date in the asset manifest.
4. Preserve the canonical Milo reference; do not replace it with generated variations.
5. Keep drafts separate from approved/canonical assets.
6. Never mark an image as uploaded until the file exists in this repository and its GitHub path has been verified.

## Current import status
The visual references listed in `ASSET-MANIFEST.md` have been generated or supplied in this conversation, but the image binaries have **not yet been uploaded** to these folders. Textual design decisions are archived elsewhere in the repository.


## Mandatory archive rule — approved project files
Every file the user approves or agrees to use as part of Milo Universe must be added to this repository, regardless of file type: images, character sheets, logos, backgrounds, storyboards, video clips, finished videos, audio, music/SFX, project files, documents, and other production assets.

### Required workflow
1. Identify the approved asset and its original file.
2. Upload the original binary to the correct folder; do not substitute a description, thumbnail, or chat link for the file.
3. Use descriptive filenames and version numbers.
4. Update `ASSET-MANIFEST.md` with type, path, approval status, date, and production status.
5. Verify the exact file exists in GitHub before reporting success.
6. If the original file cannot be accessed or uploaded, mark it **pending** and explain the blocker; never claim it is archived.
7. Keep drafts separate from approved assets. Only user-approved or explicitly agreed assets become approved/canonical.
8. Do not upload secrets, passwords, API keys, or private credentials.

### Media folders
- `images/` or the relevant `characters/`, `locations/`, `branding/`, and `storyboards/` subfolders for still images.
- `videos/working/` for source clips and drafts.
- `videos/final/` for approved final exports.
- `audio/music/` and `audio/sfx/` for approved audio.
- `project-files/` for editable source/project files.
- `documents/` for supporting documents.
