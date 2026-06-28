import type { ReactNode } from "react";

interface ReportSectionProps {
  title: string;
  children: ReactNode;
  variant?: "default" | "summary" | "info";
}

const variantStyles = {
  default: {
    container:
      "border-zinc-200/80 bg-white shadow-sm shadow-zinc-200/50",
    accent: "bg-emerald-500",
    title: "text-zinc-900",
  },
  summary: {
    container:
      "border-emerald-200/80 bg-gradient-to-br from-emerald-50 to-teal-50/80 shadow-sm shadow-emerald-100/60",
    accent: "bg-emerald-600",
    title: "text-emerald-950",
  },
  info: {
    container:
      "border-zinc-200/80 bg-white shadow-sm shadow-zinc-200/50",
    accent: "bg-zinc-900",
    title: "text-zinc-900",
  },
};

export function ReportSection({
  title,
  children,
  variant = "default",
}: ReportSectionProps) {
  const styles = variantStyles[variant];

  return (
    <section
      className={`overflow-hidden rounded-xl border ${styles.container}`}
    >
      <div className="flex">
        <div className={`w-1 shrink-0 ${styles.accent}`} aria-hidden />
        <div className="min-w-0 flex-1 px-6 py-7 sm:px-8 sm:py-8">
          <h2
            className={`mb-5 text-xs font-semibold uppercase tracking-widest ${styles.title}`}
          >
            {title}
          </h2>
          {children}
        </div>
      </div>
    </section>
  );
}
