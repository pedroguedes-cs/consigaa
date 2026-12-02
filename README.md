# consigaa

Ask Claude about your grades, absences and assessments in SIGAA, UFRN's academic system.

> **Estudante da UFRN?** O consigaa responde no Claude Desktop quantas faltas você tem, quanto precisa pra passar e o que o professor postou na Turma. Ainda está em desenvolvimento. Quando sair a primeira versão, as instruções de instalação vão estar aqui.

## How it works

consigaa is a Claude Desktop extension (`.mcpb`) that runs on the student's own computer. When the student asks something, it logs into SIGAA as them, reads the pages by replaying SIGAA's web requests and hands the data to Claude.

- No consigaa server: the password and the academic data never leave the student's computer, except to SIGAA itself.
- Read only: consigaa never changes anything in SIGAA.
- The SIGAA password is typed into Claude Desktop's own install screen and kept in the operating system's keychain.

Why it runs locally, and the alternatives that were rejected, are in [ADR 0001](docs/adr/0001-runs-on-the-students-computer.md).

## Status

In development, with no release yet. The scope of v1 is in [docs/v1-plan.md](docs/v1-plan.md) and the work is tracked in [issues](https://github.com/pedroguedes-cs/consigaa/issues).

## Repository layout

```text
consigaa/
├── mcp/     # the extension: Python project, tests and SIGAA recording tools
├── web/     # landing page (planned)
└── docs/    # v1 plan, ADRs and the recording guide
```

Domain terms follow SIGAA's own Portuguese vocabulary (Discente, Turma, Frequência...), defined in [GLOSSARY.md](GLOSSARY.md).

## Development

Requires [uv](https://docs.astral.sh/uv/).

```bash
cd mcp
uv run pytest
```

Building parsers needs real SIGAA pages. [docs/recording-guide.md](docs/recording-guide.md) explains how to record them and strip passwords and personal data before anything is committed.

Contributors using coding agents: start at [AGENTS.md](AGENTS.md).

## License

[MIT](LICENSE). consigaa is an independent project, unofficial and not affiliated with UFRN.
