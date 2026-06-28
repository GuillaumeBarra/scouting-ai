"use client";

import { useState } from "react";
import { ReportView } from "@/components/report/ReportView";
import { fetchReport, ReportFetchError } from "@/lib/api";
import type { ReportResult } from "@/types/report";
import { SearchForm } from "./SearchForm";

type PageState =
  | { status: "idle" }
  | { status: "loading"; playerName: string }
  | { status: "success"; report: ReportResult }
  | { status: "error"; message: string };

export function SearchPage() {
  const [query, setQuery] = useState("");
  const [pageState, setPageState] = useState<PageState>({ status: "idle" });

  async function handleSearch() {
    const playerName = query.trim();
    if (!playerName) return;

    setPageState({ status: "loading", playerName });

    try {
      const report = await fetchReport(playerName);
      setPageState({ status: "success", report });
    } catch (error) {
      const message =
        error instanceof ReportFetchError
          ? error.message
          : "Something went wrong. Please try again.";
      setPageState({ status: "error", message });
    }
  }

  const isLoading = pageState.status === "loading";
  const hasReport = pageState.status === "success";

  return (
    <div className="flex min-h-full flex-col items-center bg-zinc-50 px-4 sm:px-6">
      <header
        className={`flex w-full max-w-3xl flex-col items-center text-center ${
          hasReport ? "pt-12 pb-10" : "flex-1 justify-center py-20"
        }`}
      >
        <p className="mb-3 text-xs font-semibold uppercase tracking-[0.2em] text-emerald-600">
          Football Scouting
        </p>
        <h1 className="mb-3 text-3xl font-bold tracking-tight text-zinc-900 sm:text-4xl">
          Scouting AI
        </h1>
        <p className="mb-10 max-w-md text-base leading-relaxed text-zinc-600">
          Search any player to generate a structured scouting report from real
          match data and statistics.
        </p>
        <SearchForm
          value={query}
          onChange={setQuery}
          onSubmit={handleSearch}
          disabled={isLoading}
        />
      </header>

      {isLoading && (
        <div
          className="mb-12 flex items-center gap-3 text-zinc-600"
          role="status"
          aria-live="polite"
        >
          <span className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-zinc-300 border-t-emerald-600" />
          <span className="text-sm font-medium">
            Generating scouting report…
          </span>
        </div>
      )}

      {pageState.status === "error" && (
        <div
          className="mb-8 w-full max-w-lg rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-center text-sm text-red-800"
          role="alert"
        >
          {pageState.message}
        </div>
      )}

      {hasReport && (
        <main className="w-full max-w-3xl">
          <ReportView report={pageState.report} />
        </main>
      )}
    </div>
  );
}
