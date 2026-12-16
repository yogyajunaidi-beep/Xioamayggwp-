# Android guide — run Milo Blender Preview

You can start the render from your Android phone. GitHub runs Blender on its hosted runner; Blender does not need to be installed on the phone.

1. Open the repository: https://github.com/yogyajunaidi-beep/Xioamayggwp-
2. Sign in to the GitHub account that has access to the repository.
3. Open the **Actions** tab.
4. Select **Milo Blender Preview** in the workflow list.
5. Tap **Run workflow**, keep branch `main`, and confirm **Run workflow**.
6. Open the newest run. Wait until its status is green / completed.
7. Scroll to **Artifacts**, tap `milo-blender-preview`, and download the ZIP.
8. Open the ZIP in Android Files and extract the MP4. Play it to review Milo's first motion test.

If Actions is disabled, open the repository Settings → Actions → General and allow actions for the repository (only if you own or administer it). Public repositories may use standard hosted runners within GitHub's applicable free-use rules and limits.

## Troubleshooting
- **Workflow not listed:** check that the file exists at `.github/workflows/blender-preview.yml` on the default branch and refresh Actions.
- **Run workflow button missing:** check repository permissions and whether Actions are enabled.
- **Render fails:** open the failed job and copy the first red error section into ChatGPT.
- **No artifact:** the render may have failed before upload; inspect the job log.

The initial preview is intentionally short and low resolution. We will increase quality after confirming the character model and motion.
