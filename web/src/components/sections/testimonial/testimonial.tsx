import { cn } from "@/lib/utils"
import { testimonial } from "@/content/landing"

// The photo when the page passes one (an 88px file for a 44px circle), the initials otherwise.
function Avatar({ photo, className }: { photo?: string; className?: string }) {
  if (photo) {
    return (
      <img
        src={photo}
        alt=""
        width={44}
        height={44}
        loading="lazy"
        decoding="async"
        className={cn("size-11 shrink-0 rounded-full bg-muted object-cover", className)}
      />
    )
  }
  return (
    <span
      aria-hidden="true"
      className={cn(
        "flex size-11 shrink-0 items-center justify-center rounded-full bg-foreground text-small font-extrabold text-background",
        className
      )}
    >
      {testimonial.initials}
    </span>
  )
}

function Author({ photo, className }: { photo?: string; className?: string }) {
  return (
    <figcaption className={cn("flex items-center gap-3 text-small", className)}>
      <Avatar photo={photo} />
      <span className="flex flex-col text-left">
        <span className="font-semibold">{testimonial.name}</span>
        <span className="text-muted-foreground">{testimonial.role}</span>
      </span>
    </figcaption>
  )
}

// Quote mark, the quote large on the left, the author low on the right (Mobbin).
function Testimonial({ photo }: { photo?: string }) {
  return (
    <section aria-label="Depoimento" className="content py-section">
      <figure className="grid gap-8 md:grid-cols-[minmax(0,40rem)_1fr] md:items-end md:gap-16">
        <div className="flex flex-col gap-5">
          <span aria-hidden="true" className="-mb-4 text-display leading-none">
            “
          </span>
          <blockquote className="text-section font-bold tracking-tight">{testimonial.quote}</blockquote>
        </div>
        <Author photo={photo} className="md:justify-self-end md:pb-1" />
      </figure>
    </section>
  )
}

export { Testimonial }
