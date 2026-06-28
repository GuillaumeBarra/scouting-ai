const SECTION_TITLE_ALIASES: Record<string, string[]> = {
  "player info": ["player information", "player info"],
  "executive summary": ["executive summary"],
  "playing style": [
    "playing style",
    "playing style & role",
    "playing style and role",
  ],
  "key strengths": ["key strengths", "strengths"],
  "areas for development": [
    "areas for development",
    "development areas",
    "weaknesses",
  ],
  "statistical profile": ["statistical profile", "stats", "statistics"],
  "comparison players": ["comparison players", "comparisons", "player comparisons"],
};

function normalizeTitle(value: string): string {
  return value
    .toLowerCase()
    .replace(/\*+/g, "")
    .replace(/^section\s+\d+\s*[:\-—]?\s*/i, "")
    .replace(/[^a-z0-9\s&]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

function titlesMatch(header: string, sectionTitle: string): boolean {
  const normalizedHeader = normalizeTitle(header);
  const normalizedSection = normalizeTitle(sectionTitle);

  if (!normalizedHeader) return false;
  if (normalizedHeader === normalizedSection) return true;
  if (
    normalizedHeader.includes(normalizedSection) ||
    normalizedSection.includes(normalizedHeader)
  ) {
    return true;
  }

  const aliases = SECTION_TITLE_ALIASES[normalizedSection] ?? [];
  return aliases.some((alias) => normalizeTitle(alias) === normalizedHeader);
}

function isSectionHeaderLine(line: string, sectionTitle: string): boolean {
  const trimmed = line.trim();
  if (!trimmed) return false;

  if (/^section\s+\d+/i.test(trimmed)) return true;

  const markdownHeader = trimmed.match(/^#{1,6}\s+(.+)$/);
  if (markdownHeader && titlesMatch(markdownHeader[1], sectionTitle)) {
    return true;
  }

  const boldHeader = trimmed.match(/^\*\*(.+)\*\*$/);
  if (boldHeader && titlesMatch(boldHeader[1], sectionTitle)) {
    return true;
  }

  return false;
}

export function cleanSectionContent(
  content: string,
  sectionTitle: string,
): string {
  return content
    .split("\n")
    .filter((line) => !isSectionHeaderLine(line, sectionTitle))
    .join("\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

export type ContentBlock =
  | { type: "paragraph"; text: string }
  | { type: "subheading"; text: string }
  | { type: "bullets"; items: string[] }
  | { type: "numbered"; items: string[] };

function isBulletLine(line: string): boolean {
  return /^[-*•]\s+/.test(line);
}

function isNumberedLine(line: string): boolean {
  return /^\d+\.\s+/.test(line);
}

function stripListPrefix(line: string): string {
  return line.replace(/^[-*•]\s+/, "").replace(/^\d+\.\s+/, "").trim();
}

export function parseContentBlocks(content: string): ContentBlock[] {
  const lines = content.split("\n");
  const blocks: ContentBlock[] = [];
  let index = 0;

  while (index < lines.length) {
    const line = lines[index].trim();
    if (!line) {
      index += 1;
      continue;
    }

    const boldSubheading = line.match(/^\*\*(.+?)\*\*$/);
    if (boldSubheading) {
      blocks.push({ type: "subheading", text: boldSubheading[1].trim() });
      index += 1;
      continue;
    }

    if (isBulletLine(line)) {
      const items: string[] = [];
      while (index < lines.length && isBulletLine(lines[index].trim())) {
        items.push(stripListPrefix(lines[index].trim()));
        index += 1;
      }
      blocks.push({ type: "bullets", items });
      continue;
    }

    if (isNumberedLine(line)) {
      const items: string[] = [];
      while (index < lines.length && isNumberedLine(lines[index].trim())) {
        items.push(stripListPrefix(lines[index].trim()));
        index += 1;
      }
      blocks.push({ type: "numbered", items });
      continue;
    }

    const paragraphLines: string[] = [line.replace(/ {2}$/, "")];
    index += 1;
    while (index < lines.length) {
      const next = lines[index].trim();
      if (
        !next ||
        isBulletLine(next) ||
        isNumberedLine(next) ||
        /^\*\*(.+?)\*\*$/.test(next)
      ) {
        break;
      }
      paragraphLines.push(next.replace(/ {2}$/, ""));
      index += 1;
    }

    blocks.push({
      type: "paragraph",
      text: paragraphLines.join(" ").replace(/\s+/g, " ").trim(),
    });
  }

  return blocks;
}
