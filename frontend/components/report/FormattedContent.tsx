import {
  cleanSectionContent,
  parseContentBlocks,
} from "@/lib/formatSectionContent";

interface FormattedContentProps {
  content: string;
  sectionTitle: string;
  className?: string;
}

function renderInline(text: string) {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);

  return parts.map((part, index) => {
    const boldMatch = part.match(/^\*\*(.+)\*\*$/);
    if (boldMatch) {
      return (
        <strong key={index} className="font-semibold text-zinc-900">
          {boldMatch[1]}
        </strong>
      );
    }
    return part;
  });
}

export function FormattedContent({
  content,
  sectionTitle,
  className = "",
}: FormattedContentProps) {
  const cleaned = cleanSectionContent(content, sectionTitle);
  const blocks = parseContentBlocks(cleaned);

  if (blocks.length === 0) {
    return null;
  }

  return (
    <div className={`space-y-4 text-[15px] leading-relaxed text-zinc-700 ${className}`}>
      {blocks.map((block, index) => {
        switch (block.type) {
          case "subheading":
            return (
              <h3
                key={index}
                className="pt-1 text-base font-semibold text-zinc-900"
              >
                {block.text}
              </h3>
            );
          case "bullets":
            return (
              <ul key={index} className="space-y-2.5 pl-1">
                {block.items.map((item, itemIndex) => (
                  <li key={itemIndex} className="flex gap-3">
                    <span
                      aria-hidden
                      className="mt-2.5 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-500"
                    />
                    <span>{renderInline(item)}</span>
                  </li>
                ))}
              </ul>
            );
          case "numbered":
            return (
              <ol key={index} className="space-y-3 pl-1">
                {block.items.map((item, itemIndex) => (
                  <li key={itemIndex} className="flex gap-3">
                    <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-zinc-100 text-xs font-semibold text-zinc-600">
                      {itemIndex + 1}
                    </span>
                    <span className="pt-0.5">{renderInline(item)}</span>
                  </li>
                ))}
              </ol>
            );
          case "paragraph":
            return (
              <p key={index}>{renderInline(block.text)}</p>
            );
        }
      })}
    </div>
  );
}
