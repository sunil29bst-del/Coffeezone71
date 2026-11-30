// COFFEEZONE71 mark: a cup rim seen from above holding a single coffee bean.
export function LogoMark({ className = "h-9 w-9" }: { className?: string }) {
  return (
    <svg viewBox="0 0 48 48" className={className} aria-hidden="true" fill="none">
      <circle cx="24" cy="24" r="22" stroke="currentColor" strokeWidth="1.6" />
      <circle cx="24" cy="24" r="17.5" stroke="currentColor" strokeWidth="0.8" opacity="0.55" />
      <g transform="rotate(-32 24 24)">
        <ellipse cx="24" cy="24" rx="7.2" ry="10.6" fill="currentColor" />
        <path
          d="M24 13.6c-2.6 3.4-2.6 6.6 0 10.4s2.6 7 0 10.4"
          stroke="var(--logo-crease, #F5EFE6)"
          strokeWidth="1.5"
          strokeLinecap="round"
        />
      </g>
    </svg>
  );
}

export function Logo({ inverted = false, className = "" }: { inverted?: boolean; className?: string }) {
  return (
    <span
      className={`inline-flex items-center gap-2.5 ${inverted ? "text-cream" : "text-espresso"} ${className}`}
      style={{ ["--logo-crease" as string]: inverted ? "#3B2418" : "#F5EFE6" }}
    >
      <LogoMark />
      <span className="font-display text-[1.35rem] leading-none tracking-[0.06em]">
        COFFEEZONE<span className="ml-[0.08em] font-sans text-[0.72em] font-semibold tracking-normal">71</span>
      </span>
    </span>
  );
}
