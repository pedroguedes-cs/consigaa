import * as React from "react"
import { Check, FileArchive, Lock } from "lucide-react"
import { cn } from "@/lib/utils"

/*
 * The step cards' scenes. Every scene runs on the same 8s loop: it fades in, plays, holds its last
 * frame, and fades out before it starts over, so the restart never shows. Elements snap back to
 * their first frame at 94%, while the scene is hidden. The keyframes are written here, next to
 * the markup they move, and <SceneStyles /> puts them on the page.
 */

const rules: string[] = []
type Frame = [number, string]

function kf(name: string, frames: Frame[]) {
  const body = frames.map(([p, css]) => `${p}% { ${css} }`).join(" ")
  rules.push(`@keyframes ${name} { ${body} } .${name} { animation-name: ${name}; }`)
}

const HIDDEN = "opacity: 0; transform: translateY(6px) scale(.98); filter: blur(4px)"
const SHOWN = "opacity: 1; transform: none; filter: blur(0)"
const RISE = "opacity: 0; transform: translateY(10px) scale(.96); filter: blur(6px)"

// Shows an element from `at` (in % of the loop) until `until`, or until the loop ends.
function appear(name: string, at: number, o: { from?: string; to?: string; dur?: number; until?: number } = {}) {
  const { from = HIDDEN, to = SHOWN, dur = 6, until = 93 } = o
  const frames: Frame[] = [
    [0, from],
    [at, from],
    [at + dur, to],
    [until, to],
  ]
  frames.push(until < 93 ? [until + 4, from] : [94, from], [100, from])
  kf(name, frames)
}

function vanish(name: string, at: number, dur = 3) {
  kf(name, [
    [0, SHOWN],
    [at, SHOWN],
    [at + dur, HIDDEN],
    [93, HIDDEN],
    [94, SHOWN],
    [100, SHOWN],
  ])
}

function press(name: string, at: number) {
  kf(name, [
    [0, "transform: scale(1)"],
    [at, "transform: scale(1)"],
    [at + 2, "transform: scale(.94)"],
    [at + 5, "transform: scale(1)"],
    [100, "transform: scale(1)"],
  ])
}

kf("sc-cut", [
  [0, "opacity: 0; filter: blur(6px)"],
  [5, "opacity: 1; filter: blur(0)"],
  [86, "opacity: 1; filter: blur(0)"],
  [91, "opacity: 0; filter: blur(6px)"],
  [100, "opacity: 0; filter: blur(6px)"],
])

/* ------------------------------------------------------------------ shared */

const float = "bg-card shadow-lg shadow-foreground/10 ring-1 ring-border"

function Stage({ children }: { children: React.ReactNode }) {
  return (
    <div aria-hidden="true" className="relative h-84 overflow-hidden rounded-xl bg-muted text-small">
      <div className="sc sc-cut absolute inset-0 flex items-center justify-center">{children}</div>
    </div>
  )
}

function Window({ title, className, children }: { title?: string; className?: string; children: React.ReactNode }) {
  return (
    <div className={cn("flex flex-col overflow-hidden rounded-lg", float, className)}>
      <div className="relative flex h-7 shrink-0 items-center gap-1 border-b px-2.5">
        <span className="size-2 rounded-full bg-border" />
        <span className="size-2 rounded-full bg-border" />
        <span className="size-2 rounded-full bg-border" />
        {title && <span className="absolute inset-x-0 text-center text-muted-foreground">{title}</span>}
      </div>
      <div className="relative flex-1 p-3">{children}</div>
    </div>
  )
}

/* ------------------------------------------------------------------ 1: install Claude Desktop */

appear("b1-dock", 4, { from: RISE })
kf("b1-icon", [
  [0, "opacity: 0; transform: translateY(1.5rem)"],
  [14, "opacity: 0; transform: translateY(1.5rem)"],
  [22, "opacity: 1; transform: translateY(0)"],
  [27, "transform: translateY(-.6rem); animation-timing-function: cubic-bezier(.55, 0, .45, 1)"],
  [32, "transform: translateY(0)"],
  [36, "transform: translateY(-.35rem)"],
  [40, "transform: translateY(0)"],
  [93, "opacity: 1; transform: translateY(0)"],
  [94, "opacity: 0; transform: translateY(1.5rem)"],
  [100, "opacity: 0; transform: translateY(1.5rem)"],
])
appear("b1-dot", 40, { from: "opacity: 0; transform: scale(0)", to: "opacity: 1; transform: scale(1)", dur: 4 })
appear("b1-toast", 46, { from: "opacity: 0; transform: translateY(-12px) scale(.96); filter: blur(6px)", dur: 7 })

// macOS app icons are rounded squares, their corners about 22% of their size.
const MAC_ICON = "rounded-[22%] shadow-sm shadow-foreground/20"

// The Claude icon rises into the Dock and bounces as it opens; a card floats above it.
function SceneInstall() {
  return (
    <Stage>
      <div className={cn("sc b1-toast absolute top-14 flex w-56 items-center gap-3 rounded-xl p-3", float)}>
        <span
          className={cn(
            "flex size-9 items-center justify-center bg-highlight font-extrabold text-background",
            MAC_ICON,
          )}
        >
          C
        </span>
        <span className="flex flex-col">
          <span className="font-semibold">Claude instalado</span>
          <span className="text-muted-foreground">Entre com a sua conta</span>
        </span>
      </div>
      <div
        className={cn(
          "sc b1-dock absolute bottom-12 flex items-end gap-2 rounded-2xl p-2",
          float,
          "bg-card/80 backdrop-blur",
        )}
      >
        {[0, 1, 2].map((i) => (
          <span key={i} className={cn("size-10 bg-border", MAC_ICON)} />
        ))}
        <span className="flex flex-col items-center gap-1">
          <span
            className={cn(
              "sc b1-icon flex size-10 items-center justify-center bg-highlight font-extrabold text-background",
              MAC_ICON,
            )}
          >
            C
          </span>
          <span className="sc b1-dot size-1 rounded-full bg-foreground" />
        </span>
      </div>
    </Stage>
  )
}

/* ------------------------------------------------------------------ 2: download consigaa */

kf("b2-pct", [
  [0, "--pct: 0; opacity: 1"],
  [6, "--pct: 0; opacity: 1; animation-timing-function: cubic-bezier(.65, 0, .35, 1)"],
  [56, "--pct: 100"],
  [58, "opacity: 1"],
  [62, "--pct: 100; opacity: 0"],
  [93, "--pct: 100; opacity: 0"],
  [94, "--pct: 0; opacity: 1"],
  [100, "--pct: 0; opacity: 1"],
])
kf("b2-fill", [
  [0, "transform: scaleX(0)"],
  [6, "transform: scaleX(0); animation-timing-function: cubic-bezier(.65, 0, .35, 1)"],
  [56, "transform: scaleX(1)"],
  [100, "transform: scaleX(1)"],
])
kf("b2-tile", [
  [0, "background-color: var(--muted); color: var(--foreground)"],
  [56, "background-color: var(--muted); color: var(--foreground)"],
  [62, "background-color: var(--foreground); color: var(--background)"],
  [93, "background-color: var(--foreground); color: var(--background)"],
  [94, "background-color: var(--muted); color: var(--foreground)"],
  [100, "background-color: var(--muted); color: var(--foreground)"],
])
vanish("b2-m1", 58)
appear("b2-m2", 60, { dur: 4 })
vanish("b2-track", 58)
appear("b2-open", 62)

// A download card counts to 100% along a thin bar, then turns into "ready to install".
function SceneDownload() {
  return (
    <Stage>
      <div className={cn("flex w-64 flex-col gap-4 rounded-xl p-4", float)}>
        <div className="flex items-center gap-3">
          <span className="sc b2-tile flex size-10 items-center justify-center rounded-lg bg-foreground text-background">
            <FileArchive className="size-5" />
          </span>
          <span className="flex min-w-0 flex-1 flex-col">
            <span className="font-semibold">consigaa.mcpb</span>
            <span className="grid text-muted-foreground">
              <span className="sc b2-m1 [grid-area:1/1] motion-reduce:hidden">Baixando · 2,4 MB</span>
              <span className="sc b2-m2 [grid-area:1/1]">Baixado · 2,4 MB</span>
            </span>
          </span>
          <span className="sc b2-pct font-semibold tabular-nums motion-reduce:hidden" />
        </div>
        <div className="grid">
          <span className="sc b2-track h-1.5 self-center overflow-hidden rounded-full bg-muted [grid-area:1/1] motion-reduce:hidden">
            <span className="sc b2-fill block h-full origin-left rounded-full bg-foreground" />
          </span>
          <span className="sc b2-open flex h-8 items-center justify-center rounded-md bg-foreground font-semibold text-background [grid-area:1/1]">
            Abrir e instalar
          </span>
        </div>
      </div>
    </Stage>
  )
}

/* ------------------------------------------------------------------ 3: open the file and sign in */

const ringIn = "opacity: 0; transform: scale(1.04)"
const ringOn = "opacity: 1; transform: scale(1)"
appear("a3-f1", 4, { from: ringIn, to: ringOn, dur: 4, until: 34 })
appear("a3-f2", 38, { from: ringIn, to: ringOn, dur: 4, until: 62 })
kf("a3-user", [
  [0, "clip-path: inset(0 100% 0 0)"],
  [9, "clip-path: inset(0 100% 0 0); animation-timing-function: steps(11, end)"],
  [32, "clip-path: inset(0 0 0 0)"],
  [93, "clip-path: inset(0 0 0 0)"],
  [94, "clip-path: inset(0 100% 0 0)"],
  [100, "clip-path: inset(0 100% 0 0)"],
])
kf("a3-pass", [
  [0, "clip-path: inset(0 100% 0 0)"],
  [43, "clip-path: inset(0 100% 0 0); animation-timing-function: steps(8, end)"],
  [60, "clip-path: inset(0 0 0 0)"],
  [93, "clip-path: inset(0 0 0 0)"],
  [94, "clip-path: inset(0 100% 0 0)"],
  [100, "clip-path: inset(0 100% 0 0)"],
])
press("a3-btn", 68)
vanish("a3-b1", 70)
appear("a3-b2", 71, { dur: 4 })

function Field({ label, ring, children }: { label: string; ring: string; children: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-1">
      <span className="text-muted-foreground">{label}</span>
      <span className="relative flex h-8 items-center rounded-md border bg-background px-2.5">
        {children}
        <span
          className={`sc ${ring} pointer-events-none absolute -inset-px rounded-md opacity-0 ring-2 ring-foreground`}
        />
      </span>
    </div>
  )
}

// The focus ring moves from field to field as each is typed; the button turns into a check.
function SceneSignIn() {
  return (
    <Stage>
      <div className={cn("flex w-60 flex-col gap-3 rounded-xl p-4", float)}>
        <span className="flex items-center gap-2 font-semibold">
          <Lock className="size-3.5" /> Entrar no SIGAA
        </span>
        <Field label="Usuário" ring="a3-f1">
          <span className="sc a3-user inline-block whitespace-nowrap">maria.souza</span>
        </Field>
        <Field label="Senha" ring="a3-f2">
          <span className="sc a3-pass inline-block tracking-widest">••••••••</span>
        </Field>
        <span className="sc a3-btn grid h-8 place-items-center rounded-md bg-foreground font-semibold text-background">
          <span className="sc a3-b1 [grid-area:1/1] motion-reduce:hidden">Salvar</span>
          <span className="sc a3-b2 flex items-center gap-1.5 [grid-area:1/1]">
            <Check className="size-3.5" strokeWidth={3} /> Salvo
          </span>
        </span>
      </div>
    </Stage>
  )
}

/* ------------------------------------------------------------------ 4: ask */

const CHAT: [boolean, string][] = [
  [true, "Quantas faltas posso ter em Grafos?"],
  [false, "Ainda pode faltar 12 aulas."],
  [true, "E minha nota na Unidade 1?"],
  [false, "8,5."],
  [true, "Quando é a próxima prova?"],
  [false, "Quinta, às 10h30."],
]
;[4, 12, 32, 40, 62, 70].forEach((at, i) => {
  const from = "grid-template-rows: 0fr; opacity: 0; transform: translateY(8px)"
  const to = "grid-template-rows: 1fr; opacity: 1; transform: none"
  appear(`c4-${i}`, at, { from, to })
})

// 3 quick questions and answers; each new message pushes the conversation gently up.
function SceneAsk() {
  return (
    <Stage>
      <Window title="Claude" className="w-64">
        <div className="flex h-56 flex-col justify-end [mask-image:linear-gradient(to_bottom,transparent,black_3rem)]">
          {CHAT.map(([mine, text], i) => (
            <div key={i} className={`sc c4-${i} grid grid-rows-[1fr]`}>
              <div className={cn("flex overflow-hidden pt-2.5", mine && "justify-end")}>
                <span className={mine ? "rounded-lg bg-muted px-3 py-2" : ""}>{text}</span>
              </div>
            </div>
          ))}
        </div>
      </Window>
    </Stage>
  )
}

/* ------------------------------------------------------------------ styles */

const CSS = `
@property --pct { syntax: "<integer>"; inherits: true; initial-value: 100; }
.sc { animation-duration: 8s; animation-iteration-count: infinite; animation-fill-mode: both;
  animation-timing-function: cubic-bezier(.22, 1, .36, 1); }
.b2-pct::after { counter-reset: pct var(--pct); content: counter(pct) "%"; }
@media (prefers-reduced-motion: no-preference) {
  ${rules.join("\n  ")}
}
`

function SceneStyles() {
  return <style dangerouslySetInnerHTML={{ __html: CSS }} />
}

const SCENES = [SceneInstall, SceneDownload, SceneSignIn, SceneAsk]

export { SCENES, SceneStyles }
