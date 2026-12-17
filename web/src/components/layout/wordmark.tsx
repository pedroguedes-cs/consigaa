import { cn } from "@/lib/utils"
import { siteConfig } from "@/config/site"

function Wordmark({ className }: { className?: string }) {
  return (
    <span className={cn("font-extrabold tracking-tight", className)}>
      {siteConfig.name}
      <span aria-hidden="true" className="text-highlight">
        .
      </span>
    </span>
  )
}

export { Wordmark }
