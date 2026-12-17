import * as React from "react"
import { Lock, Megaphone } from "lucide-react"
import { cn } from "@/lib/utils"
import { capabilities as c } from "@/content/landing"

// A made-up Student's semester, as Claude would read it back.
const CLASSES = [
  { name: "Grafos", when: "Ter e Qui · 10h30" },
  { name: "Cálculo II", when: "Seg e Qua · 7h" },
  { name: "Banco de Dados", when: "Ter e Qui · 13h" },
  { name: "Redes", when: "Sex · 8h" },
]

const raised = "bg-card shadow-lg shadow-foreground/10 ring-1 ring-border"

// A title on top and one picture under it, cut by the card's bottom edge where it runs long.
function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <li className="scroll-rise flex h-80 flex-col overflow-hidden rounded-xl bg-muted">
      <h3 className="pt-7 text-center text-title">{title}</h3>
      <div aria-hidden="true" className="relative flex flex-1 items-center justify-center px-6 text-small">
        {children}
      </div>
    </li>
  )
}

function Classes() {
  return (
    <div className={cn("absolute inset-x-8 top-6 flex flex-col divide-y rounded-lg", raised)}>
      {CLASSES.map((k) => (
        <span key={k.name} className="flex flex-col px-4 py-2.5">
          <span className="font-semibold">{k.name}</span>
          <span className="text-muted-foreground">{k.when}</span>
        </span>
      ))}
    </div>
  )
}

function Attendance() {
  return (
    <div className="flex w-52 flex-col gap-1.5 rounded-lg bg-hero p-5 text-hero-foreground shadow-lg shadow-foreground/10">
      <span className="text-display leading-none tabular-nums">12</span>
      <span className="font-semibold">faltas ainda livres em Grafos</span>
      <span className="mt-2 flex h-2 overflow-hidden rounded-full bg-hero-foreground/15">
        <span className="w-1/3 bg-hero-foreground" />
      </span>
      <span>6 de 18 usadas</span>
    </div>
  )
}

function Grades() {
  return (
    <div className={cn("flex w-52 flex-col gap-1 rounded-lg p-5", raised)}>
      <span className="text-muted-foreground">Grafos · Unidade 1</span>
      <span className="text-display leading-none tabular-nums">8,5</span>
      <span className="mt-3 flex justify-between border-t pt-3">
        Unidade 2 <span className="font-semibold">a lançar</span>
      </span>
    </div>
  )
}

function Assessments() {
  return (
    <div className="flex items-center gap-4">
      <span className={cn("flex w-24 flex-col overflow-hidden rounded-lg text-center", raised)}>
        <span className="bg-foreground py-1 font-semibold text-hero">DEZ</span>
        <span className="pt-2 text-display leading-none tabular-nums">18</span>
        <span className="pb-2 text-muted-foreground">Qui</span>
      </span>
      <span className="flex flex-col">
        <span className="font-semibold">Prova da Unidade 2</span>
        <span className="text-muted-foreground">Grafos · 10h30</span>
      </span>
    </div>
  )
}

function Announcements() {
  return (
    <div className="relative w-60">
      <span className={cn("absolute inset-x-4 -top-3 h-full rounded-lg", raised)} />
      <span className={cn("relative flex flex-col gap-1 rounded-lg p-4", raised)}>
        <span className="flex items-center gap-1.5 text-muted-foreground">
          <Megaphone className="size-3.5" /> Cálculo II · ontem
        </span>
        <span className="font-semibold">Aula de sexta remarcada</span>
        <span className="text-muted-foreground">Passa pra segunda, às 7h.</span>
      </span>
    </div>
  )
}

// The hero's ink tile, so the one worry before typing a password reads in the brand's own shapes.
function Privacy() {
  return (
    <div className="flex flex-col items-center gap-4 text-center">
      <span className="flex size-20 items-center justify-center rounded-[30%] bg-foreground text-hero shadow-lg shadow-foreground/20">
        <Lock className="size-9" strokeWidth={2.25} />
      </span>
      <span className="flex flex-col text-muted-foreground">
        {c.privacyNote.map((line) => (
          <span key={line}>{line}</span>
        ))}
      </span>
    </div>
  )
}

function Capabilities() {
  return (
    <section aria-labelledby="perguntas" className="content py-section">
      <h2 id="perguntas" className="mx-auto mb-12 max-w-md text-center text-section tracking-tight text-balance">
        {c.title}
      </h2>
      <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Card title={c.classes}>
          <Classes />
        </Card>
        <Card title={c.attendance}>
          <Attendance />
        </Card>
        <Card title={c.grades}>
          <Grades />
        </Card>
        <Card title={c.assessments}>
          <Assessments />
        </Card>
        <Card title={c.announcements}>
          <Announcements />
        </Card>
        <Card title={c.privacy}>
          <Privacy />
        </Card>
      </ul>
    </section>
  )
}

export { Capabilities }
