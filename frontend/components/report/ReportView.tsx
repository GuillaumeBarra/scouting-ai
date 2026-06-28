import type { ReportResult, SectionKey } from "@/types/report";
import { ExecutiveSummaryCallout } from "./ExecutiveSummaryCallout";
import { PlayerInfoGrid } from "./PlayerInfoGrid";
import { SectionCard } from "./SectionCard";

interface ReportViewProps {
  report: ReportResult;
}

function getSection(report: ReportResult, key: SectionKey) {
  return report.sections.find((section) => section.section === key);
}

export function ReportView({ report }: ReportViewProps) {
  const playerInfo = getSection(report, "player_info");
  const executiveSummary = getSection(report, "executive_summary");
  const playingStyle = getSection(report, "playing_style");
  const keyStrengths = getSection(report, "key_strengths");
  const areasForDevelopment = getSection(report, "areas_for_development");
  const statisticalProfile = getSection(report, "statistical_profile");
  const comparisonPlayers = getSection(report, "comparison_players");

  return (
    <div className="flex w-full max-w-3xl flex-col gap-5 pb-16">
      {playerInfo && (
        <PlayerInfoGrid section={playerInfo} playerName={report.player_name} />
      )}
      {executiveSummary && (
        <ExecutiveSummaryCallout section={executiveSummary} />
      )}
      {playingStyle && (
        <SectionCard title="Playing Style" section={playingStyle} />
      )}
      {keyStrengths && (
        <SectionCard title="Key Strengths" section={keyStrengths} />
      )}
      {areasForDevelopment && (
        <SectionCard
          title="Areas for Development"
          section={areasForDevelopment}
        />
      )}
      {statisticalProfile && (
        <SectionCard title="Statistical Profile" section={statisticalProfile} />
      )}
      {comparisonPlayers && (
        <SectionCard title="Comparison Players" section={comparisonPlayers} />
      )}
    </div>
  );
}
