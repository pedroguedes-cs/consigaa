# Design system

The landing page's look: tokens, the rules for using them, and the components built on them. consigaa is independent, so nothing here comes from UFRN's identity: no logo, no institutional colors.

The tokens live as CSS variables in [`web/src/styles/global.css`](../web/src/styles/global.css). That file is the source of truth; this page explains it.

## Colors

| Token | Value | Where it goes |
|---|---|---|
| `--hero` (caju) | `#ffc83d` | The hero's background, and nowhere else as a background. |
| `--background` (cream) | `#fffaf0` | The body of the page, between the hero and the footer. |
| `--foreground` (ink) | `#1b1712` | Text. |
| `--card` | `#ffffff` | Cards on the cream background. |
| `--muted` | `#f5ecd9` | Soft surfaces, such as placeholders. |
| `--muted-foreground` (stone) | `#57534e` | Secondary text: descriptions, names in captions. |
| `--primary` / `--primary-foreground` | ink / caju | The main button: ink background, caju text. The outline button uses ink alone. |
| `--footer` / `--footer-foreground` | ink / cream | The footer: ink background, cream text. Secondary text and links use cream at 55%. |
| `--highlight` (red) | `#e5482f` | Large or decorative elements only: the brand dot, the favicon. |
| `--border` (sand) | `#eadfca` | Borders, when one is needed. |

Rules:

- Yellow appears as a background only in the hero. After it, it comes back only as the main button's text.
- Red is never used for body text or small labels: it doesn't reach 4.5:1 contrast on cream or white. At 24px and up it passes the 3:1 that large text needs.
- Light theme only. shadcn's `dark:` styles only apply under a `.dark` class, which nothing sets.

The shadcn variable names (`--background`, `--primary`, `--card`...) are kept so its components pick up the palette with no changes. The red is `--highlight`, not shadcn's `--accent`: shadcn uses `--accent` as the hover background of menus and outline buttons, which must stay neutral.

## Typography

Plus Jakarta Sans, bundled with the site through `@fontsource-variable/plus-jakarta-sans`, so the visitor's browser never contacts Google.

| Class | Size | Weight | Use |
|---|---|---|---|
| `text-display` | 36px on a phone to 64px on desktop | 800 | The hero headline. |
| `text-section` | 28px to 40px | 800 | Section titles. |
| `text-title` | 20px | 800 | Card titles. |
| `text-mark` | 23px | 800 | The wordmark in the footer: 1.65 times the footer text, the ratio of logo to text in the reference stripe. |
| `text-body` | 17px | 400 | Body text, the default for the page. |
| `text-small` | 14px | 400 | Captions, the requirement line under the button, the footer. |

Each class sets the size, line height and weight together. These names are registered in [`web/src/lib/utils.ts`](../web/src/lib/utils.ts) so `cn()` treats them as font sizes: add a new size there too, or `cn()` will drop it next to a text color.

## Spacing and shape

- Spacing uses Tailwind's 4px scale (`p-4` is 16px).
- `--section-y` (`py-section`, `gap-section`): the vertical space around each section, from 56px on a phone to 120px on desktop.
- `--content-max` (the `content` class): the content column, 1120px at most, with side gutters of 16px to 32px.
- `--radius` is 16px: cards use `rounded-lg`. Buttons are pills (`rounded-full`).

## Components

In [`web/src/components/`](../web/src/components/). They render to plain HTML at build time: the site ships no JavaScript.

- `ui/button.tsx`: the button, from shadcn, a pill at least 44px tall. `default` is ink with caju text, for the hero. `outline` is an ink border with ink text, for every action besides downloading consigaa in the hero and the closing band. Sizes: `sm` (36px, inside a step), `default` and `lg`. Pass `href` to render a link.
- `site-header.tsx`: the navbar. The wordmark on the left, linking home, and the download button on the right. It has no background of its own and sits on top of the hero. On a phone the button reads just "Baixar".
- `site-footer.tsx`: an ink stripe. On the left, the wordmark and "© year. Feito por Pedro Guedes.", aligned by their baseline. On the right, text links to LinkedIn, GitHub and e-mail. On a phone everything is stacked and centered.
- `site-footer-large.tsx`: the footer of the v2 page. A line about the product and 2 groups of links (Projeto, Contato) on top, the wordmark across the whole content column, and a small-print row: author, that the project is independent from UFRN, and the license.
- `wordmark.tsx`: "consigaa" followed by the red dot.

The brand's facts (name, description, author, links) live in [`web/src/config/site.ts`](../web/src/config/site.ts). Components and pages read them from there instead of writing them out.

The favicon, [`web/public/favicon.svg`](../web/public/favicon.svg), is the brand dot on a caju square.
