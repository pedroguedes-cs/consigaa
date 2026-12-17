import * as React from "react"
import { cn } from "@/lib/utils"
import { Wordmark } from "@/components/layout/wordmark"
import { siteConfig } from "@/config/site"

const LINKS = [
  { label: "LinkedIn", href: siteConfig.links.linkedin },
  { label: "GitHub", href: siteConfig.links.github },
  { label: "E-mail", href: `mailto:${siteConfig.links.email}` },
]

function SiteFooter({ className, ...props }: React.ComponentProps<"footer">) {
  const link =
    "rounded-sm text-footer-foreground/55 outline-none transition-colors hover:text-footer-foreground focus-visible:ring-2 focus-visible:ring-footer-foreground"

  return (
    <footer
      data-slot="site-footer"
      className={cn("bg-footer py-7 text-small text-footer-foreground", className)}
      {...props}
    >
      <div className="content flex flex-col items-center gap-5 text-center md:flex-row md:items-baseline md:justify-between md:text-left">
        {/* Baseline, not center: "consigaa" has almost no tall letters, so centering its box sets it visibly low. */}
        <div className="flex flex-col items-center gap-3.5 md:flex-row md:items-baseline md:gap-4">
          <Wordmark className="text-mark" />
          <p className="text-footer-foreground/55">
            © {new Date().getFullYear()}. Feito por <span className="text-footer-foreground">{siteConfig.author}</span>.
          </p>
        </div>
        <ul className="flex gap-5 md:gap-6">
          {LINKS.map((l) => (
            <li key={l.label}>
              <a href={l.href} className={link}>
                {l.label}
              </a>
            </li>
          ))}
        </ul>
      </div>
    </footer>
  )
}

export { SiteFooter }
