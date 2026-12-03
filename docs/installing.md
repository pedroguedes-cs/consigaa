# Building and installing the extension

The extension is the `mcp/` folder packed as a `.mcpb` file. Claude Desktop reads `mcp/manifest.json`, asks for the SIGAA username and password in its own install screen, and runs `src/server.py` with `uv`, which installs Python and the dependencies from `pyproject.toml` itself.

## Building

From `mcp/`, with Node.js installed:

```bash
npx @anthropic-ai/mcpb pack . consigaa.mcpb
```

`.mcpbignore` keeps the tests, the recording tools and `.venv/` out of the file.

## Installing

1. Open `consigaa.mcpb` with Claude Desktop (double-click, or drag it to Settings > Extensions).
2. Accept the warning about extensions from outside Claude's directory.
3. Fill in "Usuário do SIGAA" and "Senha do SIGAA". The password field is marked sensitive, so Claude Desktop keeps it in the computer's keychain.
4. In Settings > Extensions > consigaa, check that the extension is switched on. If it was installed before the username and password were filled in, Claude Desktop leaves it off ("missing required configuration, not enabling automatically" in `~/Library/Logs/Claude/main.log`), and filling them in later does not switch it on. While it is off, Claude does not see consigaa and may read "Turmas" as Google Classroom.
5. In a new conversation, ask "quais são minhas Turmas no SIGAA?".

Verified on macOS on 2026-12-03: Claude called `list_classes`, signed in through UFRN's SSO and listed the Student's 2 real Classes with Course code, Teachers, classroom and schedule.

## Reinstalling

Not verified yet. To check it: install a build, fill in the username and password, then open a newer `.mcpb` over it and see whether Settings > Extensions > consigaa still has both values filled. Record the answer here and in [v1-plan.md](v1-plan.md).

## What the HTML parser needs

consigaa reads SIGAA pages with Beautiful Soup and Python's built-in `html.parser`, not lxml, so nothing is compiled on the Student's computer. CI runs the tests on macOS, Windows and Linux.
