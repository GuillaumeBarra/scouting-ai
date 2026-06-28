import type { ReportResult } from "@/types/report";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ReportFetchError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
    this.name = "ReportFetchError";
  }
}

export async function fetchReport(playerName: string): Promise<ReportResult> {
  const encodedName = encodeURIComponent(playerName.trim());
  const response = await fetch(`${API_BASE_URL}/report/${encodedName}`);

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = (await response.json()) as { detail?: string };
      if (body.detail) {
        detail = body.detail;
      }
    } catch {
      // ignore JSON parse errors
    }
    throw new ReportFetchError(detail, response.status);
  }

  return response.json() as Promise<ReportResult>;
}
