import * as React from "react"
import { ArrowUp, Check, MessageCircle, Plus } from "lucide-react"
import { cn } from "@/lib/utils"
import { siteConfig } from "@/config/site"

type Message =
  | { kind: "student"; text: string }
  | { kind: "tool"; text: string }
  | { kind: "claude"; text: string }

// A made-up Student, with the tools' own titles (mcp/src/modules/*/tool.py).
const CONVERSATION: Message[] = [
  { kind: "student", text: "Quantas faltas eu ainda posso ter em Grafos?" },
  { kind: "tool", text: `${siteConfig.name} · Frequência nas Turmas` },
  {
    kind: "claude",
    text: "Você tem 6 faltas em Grafos. A turma tem 72 aulas e o mínimo é 75% de frequência, então o limite é 18. Ainda dá pra faltar 12 aulas.",
  },
  { kind: "student", text: "E quando é a próxima prova?" },
  { kind: "tool", text: `${siteConfig.name} · Próximas Avaliações` },
  { kind: "claude", text: "Na quinta, às 10h30: a avaliação da Unidade 2 de Grafos." },
]

const HISTORY = ["Faltas em Grafos", "Notas da Unidade 1", "Avisos de Cálculo II"]

/**
 * A Claude Desktop window playing a conversation once, message by message, with CSS only.
 * It is an illustration: hidden from screen readers, which get the `label` instead.
 */
function ChatDemo({
  label = "Exemplo de conversa: o Claude responde quantas faltas você ainda pode ter e quando é a próxima prova.",
  withSidebar = false,
  startAt = 0.6,
  className,
}: {
  label?: string
  withSidebar?: boolean
  startAt?: number
  className?: string
}) {
  return (
    <figure className={cn("overflow-hidden rounded-xl border bg-card text-left shadow-[0_24px_60px_-24px_rgb(27_23_18/0.35)]", className)}>
      <figcaption className="sr-only">{label}</figcaption>
      <div aria-hidden="true">
        <div className="relative flex h-10 items-center border-b px-4">
          <div className="flex gap-1.5">
            <span className="size-3 rounded-full bg-border" />
            <span className="size-3 rounded-full bg-border" />
            <span className="size-3 rounded-full bg-border" />
          </div>
          <span className="absolute inset-x-0 text-center text-small text-muted-foreground">Claude</span>
        </div>
        <div className="flex">
          {withSidebar && (
            <div className="hidden w-52 shrink-0 flex-col gap-1 border-r bg-background p-3 text-small md:flex">
              <span className="mb-2 flex items-center gap-2 rounded-md px-2 py-1.5 font-semibold">
                <Plus className="size-4" /> Nova conversa
              </span>
              {HISTORY.map((h, i) => (
                <span
                  key={h}
                  className={cn(
                    "flex items-center gap-2 truncate rounded-md px-2 py-1.5 text-muted-foreground",
                    i === 0 && "bg-muted text-foreground"
                  )}
                >
                  <MessageCircle className="size-3.5 shrink-0" /> {h}
                </span>
              ))}
            </div>
          )}
          <div className="flex min-w-0 flex-1 flex-col">
            <div className="flex min-h-[22rem] flex-col gap-3 p-4 text-small sm:p-6 sm:text-[0.9375rem]">
              {CONVERSATION.map((m, i) => (
                <ChatMessage key={i} message={m} delay={startAt + i * 0.9 + (m.kind === "student" && i > 0 ? 0.8 : 0)} />
              ))}
            </div>
            <div className="m-3 mt-0 flex items-center justify-between rounded-lg border bg-background py-2 pr-2 pl-4 text-small text-muted-foreground sm:m-4 sm:mt-0">
              Responder ao Claude...
              <span className="flex size-8 items-center justify-center rounded-md bg-foreground text-background">
                <ArrowUp className="size-4" />
              </span>
            </div>
          </div>
        </div>
      </div>
    </figure>
  )
}

function ChatMessage({ message, delay }: { message: Message; delay: number }) {
  const style: React.CSSProperties = { animationDelay: `${delay}s` }
  const appear = "motion-safe:animate-message-in"

  if (message.kind === "student") {
    return (
      <p className={cn("max-w-[85%] self-end rounded-lg bg-muted px-4 py-2.5", appear)} style={style}>
        {message.text}
      </p>
    )
  }
  if (message.kind === "tool") {
    return (
      <p
        className={cn("flex items-center gap-1.5 self-start rounded-full border px-3 py-1 text-small text-muted-foreground", appear)}
        style={style}
      >
        <Check className="size-3.5" /> {message.text}
      </p>
    )
  }
  return (
    <p className={cn("max-w-[92%] self-start", appear)} style={style}>
      {message.text}
    </p>
  )
}

export { ChatDemo }
