// The landing page's copy.

import { siteConfig } from "@/config/site"

const name = siteConfig.name

export const hero = {
  subtitle: `O ${name} liga o Claude ao seu SIGAA. Você pergunta, ele responde com os seus dados.`,
  cta: `Baixar ${name}`,
}

export const claudeDownload = "https://claude.ai/download"

// Draft: Pedro writes the real one.
export const testimonial = {
  quote:
    `Eu entrava no SIGAA toda semana só pra contar quantas faltas ainda podia ter. Fiz o ${name} pra perguntar isso ao Claude e pronto.`,
  name: "Pedro Guedes",
  role: `Criador do ${name}`,
  initials: "PG",
}

// One card per part of SIGAA the Consigaa reads, a title and one picture each.
export const capabilities = {
  title: "Pergunte do jeito que você falaria",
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
  title: "Instale uma vez, pergunte sempre",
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
  tagline: "Você pergunta, ele responde com os seus dados.",
  project: "Projeto",
  contact: "Contato",
  source: "Código no GitHub",
  download: "Baixar",
  issues: "Reportar problema",
  independent: "Projeto independente, sem vínculo com a UFRN.",
  license: "Código aberto, licença MIT.",
}
