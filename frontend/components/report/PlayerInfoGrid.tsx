import { cleanSectionContent } from "@/lib/formatSectionContent";
import { parsePlayerInfo } from "@/lib/parsePlayerInfo";
import type { SectionResult } from "@/types/report";
import { ReportSection } from "./ReportSection";

interface PlayerInfoGridProps {
  section: SectionResult;
  playerName: string;
}

const GRID_FIELDS = [
  { label: "Name", key: "name" as const },
  { label: "Age", key: "age" as const },
  { label: "Club", key: "club" as const },
  { label: "Position", key: "position" as const },
  { label: "Value", key: "value" as const },
];

function isUnavailable(section: SectionResult): boolean {
  return Boolean(section.error) || !section.content.trim();
}

export function PlayerInfoGrid({ section, playerName }: PlayerInfoGridProps) {
  if (isUnavailable(section)) {
    return (
      <ReportSection title="Player Info" variant="info">
        <p className="text-sm text-zinc-500">Section unavailable</p>
      </ReportSection>
    );
  }

  const cleaned = cleanSectionContent(section.content, "Player Info");
  const fields = parsePlayerInfo(cleaned);
  if (fields.name === "—") {
    fields.name = playerName;
  }

  return (
    <ReportSection title="Player Info" variant="info">
      <dl className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {GRID_FIELDS.map(({ label, key }) => (
          <div
            key={key}
            className="rounded-lg border border-zinc-100 bg-zinc-50 px-4 py-3.5"
          >
            <dt className="text-xs font-medium uppercase tracking-wide text-zinc-500">
              {label}
            </dt>
            <dd className="mt-1.5 text-base font-medium text-zinc-900">
              {fields[key]}
            </dd>
          </div>
        ))}
      </dl>
    </ReportSection>
  );
}
