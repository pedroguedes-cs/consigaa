// The landing page's copy.

import { siteConfig } from "@/config/site"

const name = siteConfig.name

// The hero's subtitle ends with it, and the footer repeats it alone.
const justAsk = "É só perguntar, sem abrir o site."

export const hero = {
  subtitle: `O ${name} liga o Claude ao seu SIGAA. ${justAsk}`,
  cta: `Baixar ${name}`,
}

export const claudeDownload = "https://claude.ai/download"

export const testimonial = {
  quote: `O SIGAA tem tudo, mas achar uma informação simples leva vários passos. Com o ${name}, é uma pergunta e pronto.`,
  name: "Pedro Guedes",
  role: `Aluno da UFRN e criador do ${name}`,
  initials: "PG",
}

// One card per part of SIGAA the Consigaa reads, a title and one picture each.
export const capabilities = {
  title: "Tudo que você procuraria no SIGAA",
  classes: "Turmas",
  attendance: "Faltas",
  grades: "Notas",
  assessments: "Avaliações",
  announcements: "Notícias",
  privacy: "Só leitura",
  privacyNote: ["Só consulta, nunca altera nada.", "Sua senha não sai do seu computador."],
}

// The 4 steps, one short line each.
export const steps = {
  title: "Pronto em 4 passos",
  items: [
    { title: "Instale o Claude Desktop", text: "No Mac ou no Windows." },
    { title: `Baixe o ${name}`, text: "Um arquivo só: consigaa.mcpb." },
    { title: "Abra o arquivo", text: "Entre com seu usuário e senha do SIGAA." },
    { title: "Pergunte", text: "Sobre faltas, notas, provas e avisos." },
  ],
}

export const closing = {
  // 2 tones: the first line muted, the second in ink.
  lead: "Pare de abrir o SIGAA",
  title: "só pra contar faltas.",
  note: "Grátis e de código aberto. Precisa do Claude Desktop.",
  source: "Ver o código no GitHub",
}

// The footer: a line about the product, 2 groups of links and the small print.
export const footer = {
  tagline: justAsk,
  project: "Projeto",
  contact: "Contato",
  source: "Código no GitHub",
  download: "Baixar",
  issues: "Reportar problema",
  independent: "Feito por um aluno, sem vínculo oficial com a UFRN.",
  license: "Licença MIT.",
}
