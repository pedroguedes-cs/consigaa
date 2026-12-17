import * as React from "react"
import {
  Bell,
  BookOpen,
  Calculator,
  CalendarDays,
  ChartColumn,
  ClipboardCheck,
  Clock,
  Download,
  FileUp,
  GraduationCap,
  MapPin,
  Newspaper,
  UserCheck,
  type LucideIcon,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { siteConfig } from "@/config/site"
import { ChatDemo } from "./chat-demo"
import { hero } from "@/content/landing"

const TILES = [
  "bg-foreground text-background",
  "bg-card text-foreground",
  "bg-highlight text-background",
  "bg-background text-foreground",
  "bg-card text-highlight",
]

// The Student's academic life, 4 icons per slot. No icon repeats, so two slots never show the same one.
const SLOTS: { Icon: LucideIcon; tile: string }[][] = [
  [
    { Icon: ClipboardCheck, tile: TILES[0] },
    { Icon: GraduationCap, tile: TILES[2] },
    { Icon: Clock, tile: TILES[1] },
    { Icon: Calculator, tile: TILES[3] },
  ],
  [
    { Icon: CalendarDays, tile: TILES[1] },
    { Icon: UserCheck, tile: TILES[0] },
    { Icon: BookOpen, tile: TILES[4] },
    { Icon: MapPin, tile: TILES[2] },
  ],
  [
    { Icon: Newspaper, tile: TILES[2] },
    { Icon: FileUp, tile: TILES[3] },
    { Icon: Bell, tile: TILES[0] },
    { Icon: ChartColumn, tile: TILES[1] },
  ],
]

const SLOT_OPENS = 1.4 // seconds after load, once the headline is in
const FIRST_SWAP = 3.2 // the first icon change; then one change every 2s, the slots taking turns
const HOLD = 6 // how long an icon stays: 3 slots x 2s; motion.css loops 4 icons in 24s

/**
 * A space between two words that opens into an icon, then keeps swapping it (motion.css).
 * Put no spaces around it: it is the space.
 */
function IconSlot({ index }: { index: number }) {
  const slotStyle = { "--slot-delay": `${SLOT_OPENS + index * 0.06}s` } as React.CSSProperties
  return (
    <span aria-hidden="true" className="hero-slot" style={slotStyle}>
      <span className="hero-slot-inner">
        {SLOTS[index].map(({ Icon, tile }, j) => (
          <span
            key={j}
            className={`hero-icon-layer ${tile}`}
            style={{ "--swap-delay": `${FIRST_SWAP + index * 2 + (j - 1) * HOLD}s` } as React.CSSProperties}
          >
            <Icon className="size-[0.5em]" strokeWidth={2.25} />
          </span>
        ))}
      </span>
    </span>
  )
}

function Hero() {
  return (
    <section className="bg-hero text-hero-foreground">
      <div className="content flex flex-col items-center gap-8 pt-12 pb-section text-center md:pt-20">
        <h1 className="text-display tracking-tight text-balance">
          <span className="hero-line">
            Pergunte
            <IconSlot index={0} />
            ao Claude
          </span>
          <span className="hero-line">
            sobre suas faltas
            <IconSlot index={1} />e
          </span>
          <span className="hero-line">
            notas
            <IconSlot index={2} />
            do SIGAA
          </span>
        </h1>
        <p className="hero-reveal max-w-[34rem]">{hero.subtitle}</p>
        <div className="hero-reveal" style={{ "--reveal-delay": "0.26s" } as React.CSSProperties}>
          <Button href={siteConfig.links.download} size="lg">
            <Download /> {hero.cta}
          </Button>
        </div>
        <div className="hero-reveal w-full max-w-3xl pt-6" style={{ "--reveal-delay": "0.34s" } as React.CSSProperties}>
          <ChatDemo startAt={2.2} />
        </div>
      </div>
    </section>
  )
}

export { Hero, SLOTS }
