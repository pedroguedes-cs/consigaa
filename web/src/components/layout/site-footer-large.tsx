import * as React from "react"
import { cn } from "@/lib/utils"
import { Wordmark } from "@/components/layout/wordmark"
import { siteConfig } from "@/config/site"
import { footer } from "@/content/landing"

const GROUPS = [
  {
    label: footer.project,
    links: [
      { label: footer.source, href: siteConfig.links.repo },
      { label: footer.download, href: siteConfig.links.download },
      { label: footer.issues, href: `${siteConfig.links.repo}/issues` },
    ],
  },
  {
    label: footer.contact,
    links: [
      { label: "LinkedIn", href: siteConfig.links.linkedin },
      { label: "E-mail", href: `mailto:${siteConfig.links.email}` },
    ],
  },
]

const link =
  "rounded-sm outline-none transition-colors hover:text-hero focus-visible:ring-2 focus-visible:ring-footer-foreground"

// The page ends on the brand: 2 small groups of links, the wordmark across the whole width, the small print.
function SiteFooterLarge({ className, ...props }: React.ComponentProps<"footer">) {
  return (
    <footer
      data-slot="site-footer"
      className={cn("overflow-hidden bg-footer pt-16 pb-8 text-small text-footer-foreground", className)}
      {...props}
    >
      <div className="content flex flex-col gap-12">
        <div className="flex flex-col gap-10 md:flex-row md:justify-between">
          <p className="max-w-xs text-body">{footer.tagline}</p>
          <nav aria-label="Rodapé" className="flex gap-16">
            {GROUPS.map((g) => (
              <div key={g.label} className="flex flex-col gap-3">
                <h2 className="font-semibold tracking-wide text-footer-foreground/55 uppercase">{g.label}</h2>
                <ul className="flex flex-col gap-2">
                  {g.links.map((l) => (
                    <li key={l.label}>
                      <a href={l.href} className={link}>
                        {l.label}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>
        </div>
        {/* Sized to the viewport so the 9 letters span the content column. */}
        <Wordmark className="block pb-[0.08em] text-[clamp(4.5rem,19vw,14.5rem)] leading-[0.8] tracking-[-0.04em]" />
        <div className="flex flex-col gap-2 border-t border-footer-foreground/15 pt-6 text-footer-foreground/55 md:flex-row md:justify-between">
          <p>
            © {new Date().getFullYear()}. Feito por <span className="text-footer-foreground">{siteConfig.author}</span>.
          </p>
          <p>{footer.independent}</p>
          <p>{footer.license}</p>
        </div>
      </div>
    </footer>
  )
}

export { SiteFooterLarge }
