---
status: accepted (v1 only; expected to be superseded)
---

# consigaa runs on the student's computer, not on a server

This is a stepping stone, not the destination: running locally isn't the best experience, but it's the easiest safe way to ship v1. SIGAA has no API open to us (UFRN's official API only registers apps for UFRN staff, and we chose not to depend on the institution), so reading a Discente's data means logging into SIGAA as them. v1 ships as a local extension for a desktop AI app: the SIGAA password is entered in the AI app's own settings, kept in the computer's keychain, and used only by consigaa running on that same computer. There is no consigaa server, so there is nothing of the student's for us to hold or leak.

## Considered Options

- **Hosted server holding the password** (stored encrypted, used once, kept in memory, or a "keep me connected" checkbox): rejected after a [clickable test](0001-connect-flows.html). A consigaa page asking for the SIGAA password feels like phishing, whatever it promises about encryption. The same password also opens Moodle and eduroam.
- **Browser extension syncing data to a hosted server**: keeps the password on SIGAA's own page and works from the phone, but adds a JavaScript extension plus a server holding academic data. Kept as the likely path if v1 proves the idea.
- **UFRN's official OAuth login**: the best experience and no scraping, but it needs a UFRN staff member to register the app. Blocked by choice, not by technology.

## Consequences

- Works only in Claude Desktop (macOS and Windows) on the computer where it's installed. Phone and web can't reach it.
- Distributed as a side-loaded `.mcpb` file. Claude's directory no longer accepts desktop extensions, so there is no reviewed listing to soften the install warning, and updates need a manual reinstall.
- No hosting costs and no LGPD custody of student data on our side.
- Scraping happens from each student's own machine and IP, so there is no single server for UFRN to rate-limit or block.
