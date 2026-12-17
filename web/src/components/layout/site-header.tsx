import * as React from "react"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { Wordmark } from "@/components/layout/wordmark"
import { siteConfig } from "@/config/site"

// No background of its own: it sits on top of the hero.
function SiteHeader({ className, ...props }: React.ComponentProps<"header">) {
  return (
    <header data-slot="site-header" className={cn("py-4", className)} {...props}>
      <div className="content flex items-center justify-between gap-4">
        <a href="/" className="rounded-sm outline-none focus-visible:ring-2 focus-visible:ring-ring">
          <Wordmark className="text-title" />
        </a>
        <Button href={siteConfig.links.download}>
          <span>
            Baixar<span className="max-sm:hidden"> {siteConfig.name}</span>
          </span>
        </Button>
      </div>
    </header>
  )
}

export { SiteHeader }
