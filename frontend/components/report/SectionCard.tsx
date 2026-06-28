import type { SectionResult } from "@/types/report";
import { FormattedContent } from "./FormattedContent";
import { ReportSection } from "./ReportSection";

interface SectionCardProps {
  title: string;
  section: SectionResult;
}

function isUnavailable(section: SectionResult): boolean {
  return Boolean(section.error) || !section.content.trim();
}

export function SectionCard({ title, section }: SectionCardProps) {
  return (
    <ReportSection title={title}>
      {isUnavailable(section) ? (
        <p className="text-sm text-zinc-500">Section unavailable</p>
      ) : (
        <FormattedContent content={section.content} sectionTitle={title} />
      )}
    </ReportSection>
  );
}
