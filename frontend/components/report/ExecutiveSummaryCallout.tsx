import type { SectionResult } from "@/types/report";
import { FormattedContent } from "./FormattedContent";
import { ReportSection } from "./ReportSection";

interface ExecutiveSummaryCalloutProps {
  section: SectionResult;
}

function isUnavailable(section: SectionResult): boolean {
  return Boolean(section.error) || !section.content.trim();
}

export function ExecutiveSummaryCallout({
  section,
}: ExecutiveSummaryCalloutProps) {
  return (
    <ReportSection title="Executive Summary" variant="summary">
      {isUnavailable(section) ? (
        <p className="text-sm text-emerald-800/70">Section unavailable</p>
      ) : (
        <FormattedContent
          content={section.content}
          sectionTitle="Executive Summary"
          className="text-[16px] leading-7 text-emerald-950/90"
        />
      )}
    </ReportSection>
  );
}
