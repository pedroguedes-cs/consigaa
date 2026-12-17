import { ArrowUpRight, Download, Lock } from "lucide-react"
import { Button } from "@/components/ui/button"
import { siteConfig } from "@/config/site"
import { claudeDownload, hero, stepsCompact } from "@/content/landing"

// What each step adds besides its text. Only the download in the hero and the closing is a filled button.
function StepExtra({ index }: { index: number }) {
  if (index === 0) {
    return (
      <Button href={claudeDownload} variant="outline" size="sm">
        Baixar o Claude Desktop <ArrowUpRight />
      </Button>
    )
  }
  if (index === 1) {
    return (
      <Button href={siteConfig.links.download} variant="outline" size="sm">
        <Download /> {hero.cta}
      </Button>
    )
  }
  if (index === 2) {
    return (
      <p className="flex items-center gap-1.5 text-small text-muted-foreground">
        <Lock className="size-3.5 shrink-0" /> A senha fica no seu computador.
      </p>
    )
  }
  return null
}

// Installing is support information, so the 4 steps share one row instead of a screen each.
function StepsCompact() {
  return (
    <section aria-labelledby="passos" className="border-y bg-muted">
      <div className="content py-section">
        <h2 id="passos" className="mb-12 text-section tracking-tight">
          {stepsCompact.title}
        </h2>
        <ol className="relative grid gap-10 sm:grid-cols-2 lg:grid-cols-4 lg:gap-8">
          {/* The line that joins the numbers, behind them. */}
          <span aria-hidden="true" className="absolute top-5 right-8 left-5 hidden h-px bg-foreground/20 lg:block" />
          {stepsCompact.steps.map((s, i) => (
            <li key={s.title} className="scroll-rise relative flex flex-col items-start gap-3">
              <span className="flex size-10 items-center justify-center rounded-full bg-primary font-extrabold text-primary-foreground tabular-nums ring-8 ring-muted">
                {i + 1}
              </span>
              <h3 className="mt-2 text-title">{s.title}</h3>
              <p className="text-muted-foreground">{s.text}</p>
              <StepExtra index={i} />
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}

export { StepsCompact }
