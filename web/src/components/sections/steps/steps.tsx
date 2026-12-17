import { Download, Lock } from "lucide-react"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { siteConfig } from "@/config/site"
import { claudeDownload, hero, passwordNote, steps } from "@/content/landing"
import { SCENES, SceneStyles } from "./scenes"

const link =
  "font-semibold underline underline-offset-4 rounded-sm outline-none focus-visible:ring-2 focus-visible:ring-ring"

// What each step adds besides its text: a link, the download button or the password note.
function StepExtra({ index, button = false }: { index: number; button?: boolean }) {
  if (index === 0) {
    return (
      <a href={claudeDownload} className={link}>
        Baixar o Claude Desktop
      </a>
    )
  }
  if (index === 1) {
    return button ? (
      <Button href={siteConfig.links.download} variant="outline" className="self-start">
        <Download /> {hero.cta}
      </Button>
    ) : (
      <a href={siteConfig.links.download} className={link}>
        {hero.cta}
      </a>
    )
  }
  if (index === 2) {
    return (
      <p className="flex gap-2 text-small text-muted-foreground">
        <Lock className="mt-0.5 size-4 shrink-0" /> {passwordNote}
      </p>
    )
  }
  return null
}

function Heading({ className }: { className?: string }) {
  return (
    <h2 id="passos" className={cn("text-section tracking-tight", className)}>
      Pronto em 4 passos
    </h2>
  )
}

// The steps zigzag. Each big number inks in as its step reaches the middle of the screen, and each
// window grows in as it scrolls into view, then plays that step's moment in a loop.
function Steps() {
  return (
    <section aria-labelledby="passos" className="content py-section">
      <SceneStyles />
      <Heading className="mb-16 text-center" />
      <ol className="flex flex-col gap-16 md:gap-24">
        {steps.map((s, i) => {
          const flip = i % 2 === 1
          const Scene = SCENES[i]
          return (
            <li
              key={s.title}
              className={cn(
                "grid items-center gap-8 md:gap-16",
                flip ? "md:grid-cols-[1.2fr_1fr]" : "md:grid-cols-[1fr_1.2fr]",
              )}
            >
              <div className={cn("scroll-rise flex flex-col items-start gap-3", flip && "md:order-2")}>
                <span aria-hidden="true" className="scroll-ink text-display leading-none font-extrabold tabular-nums">
                  0{i + 1}
                </span>
                <h3 className="text-section tracking-tight">{s.title}</h3>
                <p className="max-w-[26rem] text-muted-foreground">{s.text}</p>
                <StepExtra index={i} button />
              </div>
              <div className={cn("scroll-grow", flip && "md:order-1")}>
                <Scene />
              </div>
            </li>
          )
        })}
      </ol>
    </section>
  )
}

export { Steps }
