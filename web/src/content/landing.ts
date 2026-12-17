// The landing page's copy, shared by every version of a section so they differ only in layout.

export const hero = {
  subtitle: "O consigaa liga o Claude ao seu SIGAA. Você pergunta, ele responde com os seus dados.",
  cta: "Baixar consigaa",
}

export const claudeDownload = "https://claude.ai/download"

export const passwordNote = "Sua senha fica guardada no seu computador. Ninguém mais tem acesso."

export const steps = [
  {
    title: "Instale o Claude Desktop",
    text: "Baixe o app do Claude pro Mac ou Windows e entre com a sua conta.",
  },
  {
    title: "Baixe o consigaa",
    text: "É um arquivo só, o consigaa.mcpb.",
  },
  {
    title: "Abra o arquivo e entre",
    text: "O Claude Desktop abre a instalação. Coloque o seu usuário e a sua senha do SIGAA.",
  },
  {
    title: "Pergunte",
    text: "Abra uma conversa e pergunte sobre suas faltas, notas, avaliações e notícias das turmas.",
  },
]

// Draft: Pedro writes the real one.
export const testimonial = {
  quote:
    "Eu entrava no SIGAA toda semana só pra contar quantas faltas ainda podia ter. Fiz o consigaa pra perguntar isso ao Claude e pronto.",
  name: "Pedro Guedes",
  role: "Criador do consigaa",
  initials: "PG",
}

// v2: one card per part of SIGAA the consigaa reads, a title and one picture each.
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

// v2: the same 4 steps, cut to one short line each.
export const stepsCompact = {
  title: "Instale uma vez, pergunte sempre",
  steps: [
    { title: "Instale o Claude Desktop", text: "No Mac ou no Windows." },
    { title: "Baixe o consigaa", text: "Um arquivo só: consigaa.mcpb." },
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

// v2's footer: a line about the product, 2 groups of links and the small print.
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
