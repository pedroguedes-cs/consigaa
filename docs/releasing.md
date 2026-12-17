# Releasing a new version

A release is a GitHub Release with `consigaa.mcpb` attached. The [Release workflow](../.github/workflows/release.yml) builds and publishes it when a version tag is pushed. Nothing is deployed: the extension runs on each Student's computer.

## Steps

1. Raise `version` in `mcp/manifest.json`, for example from `0.8.0` to `0.9.0`, and merge it into `main`. Claude Desktop ignores a `.mcpb` whose version is already installed (see [installing.md](installing.md#reinstalling)).
2. From an up-to-date `main`, tag that commit with the same version and push the tag:

   ```bash
   git tag v0.9.0
   git push origin v0.9.0
   ```

3. Wait for the Release workflow in the Actions tab. It:
   - runs the tests on Linux, macOS and Windows;
   - stops if the tag is not `v` plus the manifest's version;
   - builds `consigaa.mcpb` from `mcp/`;
   - creates the release `v0.9.0` with `consigaa.mcpb` attached and notes generated from the merged PRs.

If the workflow fails, fix the cause, delete the tag (`git push --delete origin v0.9.0` and `git tag -d v0.9.0`) and push it again from the fixed commit.

## What the release changes for Students

- The landing page's download button points to `https://github.com/pedroguedes-cs/consigaa/releases/latest/download/consigaa.mcpb`, which now serves the new file. The site needs no new deploy.
- consigaa asks GitHub for the latest release when Claude Desktop opens and every 24 hours while it stays open. When the release is newer than the installed version, the first tool answer of the session tells Claude, who passes the warning and a link to the landing page, `https://consigaa.pages.dev`, on to the Student. The request sends nothing about the Student.

Tags must be 3 numbers, `vX.Y.Z`. consigaa compares them as numbers, so `v0.10.0` comes after `v0.9.0`, and it ignores drafts, pre-releases and tags it cannot read.
