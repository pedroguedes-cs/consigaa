// The brand's facts, in one place: every page and component reads them from here.
export const siteConfig = {
  name: "Consigaa",
  description: "Pergunte ao Claude sobre suas faltas e notas no SIGAA.",
  author: "Pedro Guedes",
  links: {
    repo: "https://github.com/pedroguedes-cs/consigaa",
    // The file itself: release.yml names it the same in every release. Works once the first release exists.
    download: "https://github.com/pedroguedes-cs/consigaa/releases/latest/download/consigaa.mcpb",
    github: "https://github.com/pedroguedes-cs",
    linkedin: "https://www.linkedin.com/in/pedroguedes-cs/",
    email: "pedroguedescs@gmail.com",
  },
} as const
