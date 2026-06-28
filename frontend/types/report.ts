export type SectionKey =
  | "player_info"
  | "executive_summary"
  | "playing_style"
  | "key_strengths"
  | "areas_for_development"
  | "statistical_profile"
  | "comparison_players";

export interface SectionResult {
  section: SectionKey;
  content: string;
  sources: string[];
  error?: string;
}

export interface ReportResult {
  player_name: string;
  sections: SectionResult[];
}

export interface PlayerInfoFields {
  name: string;
  age: string;
  club: string;
  position: string;
  value: string;
}
