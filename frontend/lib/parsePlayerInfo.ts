import type { PlayerInfoFields } from "@/types/report";

const FIELD_LABELS: { key: keyof PlayerInfoFields; labels: string[] }[] = [
  { key: "name", labels: ["full name", "name"] },
  { key: "age", labels: ["age"] },
  { key: "club", labels: ["current club", "club"] },
  { key: "position", labels: ["position(s)", "position", "positions"] },
  { key: "value", labels: ["estimated market value", "market value", "value"] },
];

function normalizeLabel(label: string): string {
  return label.toLowerCase().replace(/\*+/g, "").trim();
}

function parseLine(line: string): { label: string; value: string } | null {
  const trimmed = line.trim();
  if (!trimmed) return null;

  const match = trimmed.match(/^[-*•]?\s*(.+?)\s*:\s*(.+)$/);
  if (!match) return null;

  return { label: normalizeLabel(match[1]), value: match[2].trim() };
}

export function parsePlayerInfo(content: string): PlayerInfoFields {
  const fields: PlayerInfoFields = {
    name: "—",
    age: "—",
    club: "—",
    position: "—",
    value: "—",
  };

  for (const line of content.split("\n")) {
    const parsed = parseLine(line);
    if (!parsed) continue;

    for (const { key, labels } of FIELD_LABELS) {
      if (labels.includes(parsed.label) && fields[key] === "—") {
        fields[key] = parsed.value;
      }
    }
  }

  return fields;
}
