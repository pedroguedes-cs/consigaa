# Building and installing the extension

The extension is the `mcp/` folder packed as a `.mcpb` file. Claude Desktop reads `mcp/manifest.json`, asks for the SIGAA username and password in its own install screen, and runs `src/server.py` with `uv`, which installs Python and the dependencies from `pyproject.toml` itself.

## Building

From `mcp/`, with Node.js installed:

```bash
npx @anthropic-ai/mcpb pack . consigaa.mcpb
```

`.mcpbignore` keeps the tests, the recording tools and `.venv/` out of the file.

## Installing

1. Open `consigaa.mcpb` with Claude Desktop (double-click, or drag it to Settings > Plugins).
2. Accept the warning about extensions from outside Claude's directory.
3. Fill in "Usuário do SIGAA" and "Senha do SIGAA". The password field is marked sensitive, so Claude Desktop keeps it in the computer's keychain.
4. In Settings > Plugins > consigaa, check that the extension is switched on. If it was installed before the username and password were filled in, Claude Desktop leaves it off ("missing required configuration, not enabling automatically" in `~/Library/Logs/Claude/main.log`), and filling them in later does not switch it on. While it is off, Claude does not see consigaa and may read "Turmas" as Google Classroom.
5. In a new conversation, ask "quais são minhas Turmas no SIGAA?".

To change the username or password later: Settings > Plugins > consigaa > Settings. Seen on macOS on 2026-12-14; on 2026-12-03 the section was called Extensions.

Verified on macOS on 2026-12-03: Claude called `list_classes`, signed in through UFRN's SSO and listed the Student's 2 real Classes with Course code, Teachers, classroom and schedule.

## Reinstalling

To ship a new build to Students, follow [releasing.md](releasing.md). Whether you pack it yourself or the Release workflow does, raise `version` in `manifest.json` first. Claude Desktop does nothing when it opens a `.mcpb` with the version already installed: the log shows "Handling DXT/MCPB file" and no install.

Opening a newer `.mcpb` shows the extension's screen with an "Update" button. The update keeps the username, the password and the switched-on state, so the Student types nothing again. The log shows "already exists, preserving settings and removing old version", then "Restoring settings".

Verified on macOS on 2026-12-03: updating from 0.1.0 to 0.1.1 asked for nothing, and Claude listed the Student's Classes right after.

## What the HTML parser needs

consigaa reads SIGAA pages with Beautiful Soup and Python's built-in `html.parser`, not lxml, so nothing is compiled on the Student's computer. CI runs the tests on macOS, Windows and Linux.
