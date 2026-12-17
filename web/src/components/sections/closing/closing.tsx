import * as React from "react"
import { Code, Download } from "lucide-react"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { siteConfig } from "@/config/site"
import { closing, hero } from "@/content/landing"
import { SLOTS } from "@/components/sections/hero/hero"

// The hero's 12 icons, 6 a side.
const ICONS = SLOTS.flat()
const SIDES = [ICONS.slice(0, 6), ICONS.slice(6)]

// One curved wheel of tiles (motion.css). Each icon starts its loop a step later than the one before,
// so the 6 fill the 5 places in view and the hidden one.
function Wheel({ icons, side }: { icons: typeof ICONS; side: "left" | "right" }) {
  const out = { "--out": side === "left" ? "-1.5rem" : "1.5rem" } as React.CSSProperties
  return (
    <div
      aria-hidden="true"
      className={cn("relative hidden h-80 w-32 lg:block", side === "right" && "wheel-down")}
      style={out}
    >
      {icons.map(({ Icon, tile }, i) => (
        <span
          key={i}
          className={cn(
            "wheel-icon flex size-20 items-center justify-center rounded-[30%] shadow-lg shadow-foreground/15 ring-1 ring-foreground/10",
            tile,
          )}
          style={{ animationDelay: `${-i * 2}s` }}
        >
          <Icon className="size-9" strokeWidth={2.25} />
        </span>
      ))}
    </div>
  )
}

// The hero's yellow and its icons again, so the page closes the way it opens.
function Closing() {
  return (
    <section aria-labelledby="baixar" className="bg-hero text-hero-foreground">
      <div className="content grid items-center gap-8 py-section lg:max-w-[64rem] lg:grid-cols-[auto_1fr_auto]">
        <Wheel icons={SIDES[0]} side="left" />
        <div className="flex flex-col items-center gap-6 text-center">
          <h2 id="baixar" className="text-display tracking-tight text-balance">
            <span className="block text-hero-foreground/55">{closing.lead}</span>
            <span className="block">{closing.title}</span>
          </h2>
          <p className="max-w-md text-hero-foreground/75">{closing.note}</p>
          <div className="flex flex-col items-center gap-3 sm:flex-row">
            <Button href={siteConfig.links.download} size="lg">
              <Download /> {hero.cta}
            </Button>
            <Button href={siteConfig.links.repo} variant="outline" size="lg">
              <Code /> {closing.source}
            </Button>
          </div>
        </div>
        <Wheel icons={SIDES[1]} side="right" />
      </div>
    </section>
  )
}

export { Closing }
