---
name: local-install
description: Pack the extension with a new version, update it in the maintainer's Claude Desktop, confirm the update, and hand over 3 questions to try it.
disable-model-invocation: true
---

Puts the current branch's extension into the maintainer's own Claude Desktop (macOS) so they can try it with their real SIGAA account. The install screen and the questions in Claude Desktop are theirs; every other step is yours. Talk to the maintainer in pt-BR.

Paths used below:

- `INSTALLED`: `~/Library/Application Support/Claude/Claude Extensions/local.mcpb.pedro-guedes.consigaa`
- `SETTINGS`: `~/Library/Application Support/Claude/Claude Extensions Settings/local.mcpb.pedro-guedes.consigaa.json`
- `LOG`: `~/Library/Logs/Claude/main.log`

## 1. Pick the version

Read `version` in `mcp/manifest.json` and in `INSTALLED/manifest.json` (missing folder: first install). Start from the higher of the 2. Claude Desktop ignores a `.mcpb` whose version is not above the installed one.

Find the last commit that changed the version (`git log -G'"version"' -1 -- mcp/manifest.json`) and read what came after it. Bump the minor when a tool was added or answers something new, the patch otherwise.

Done when the new version is written in `mcp/manifest.json` and is above both.

## 2. Test and pack

From `mcp/`:

```bash
uv run pytest -q
npx -y @anthropic-ai/mcpb pack . consigaa.mcpb
```

The tests must be green before packing; a red run stops the skill and goes to the maintainer as is. Done when the pack's "Archive Contents" holds only `manifest.json`, `pyproject.toml`, `uv.lock` and files under `src/`.

## 3. Commit the version

Commit `mcp/manifest.json` alone: `chore(mcp): sobe a versão pra X.Y.Z`. The committed version is what step 1 reads next time.

## 4. Open the install screen

Note the time, then run `open mcp/consigaa.mcpb`. Tell the maintainer to click "Update" (or, on a first install, follow `docs/installing.md`), and wait for their word that it is done.

## 5. Confirm the update

Check all 3, reading only `LOG` lines after the time from step 4:

- `INSTALLED/manifest.json` has the new version.
- `LOG` has "preserving settings" and "Restoring settings" for consigaa, then "Connected to consigaa (N tools)" with N equal to the tools in `mcp/manifest.json`.
- `SETTINGS` has `"isEnabled": true`. Read that key alone: the file also holds the SIGAA username.

A failed check goes to the maintainer with the line that shows it. `isEnabled` false means switching consigaa on in Settings > Plugins > consigaa.

## 6. Hand over the questions

Write 3 questions a Student would type, in pt-BR and everyday words, that exercise what changed since the previous version (the commits from step 1). Use names of the maintainer's real Classes: the consigaa `list_classes` tool gives them when this session has it, the maintainer otherwise.

Give the 3 questions together in one `text` code block, one per line and nothing else in it, so the maintainer copies them in one go into a new Claude Desktop conversation. After the block, a list says, for each question, which SIGAA page to compare the answer with.
