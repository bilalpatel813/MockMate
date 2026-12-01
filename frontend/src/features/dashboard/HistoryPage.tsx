import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { DashboardLayout } from "../../components/layout/DashboardLayout";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { analyticsService } from "../../services/analyticsService";
import type { HistoryData } from "../../services/analyticsService";
import { formatDate } from "../../utils/formatDate";

const choices: Record<string, string[]> = {
  role: ["Python Developer", "Java Developer", "Frontend Developer", "Backend Developer", "Full Stack Developer", "Data Analyst", "Machine Learning Engineer", "Custom"],
  mode: ["MCQ", "TEXT"],
  difficulty: ["BEGINNER", "INTERMEDIATE", "ADVANCED"],
  status: ["DRAFT", "GENERATING", "READY", "IN_PROGRESS", "COMPLETED"],
};

export function HistoryPage() {
  const [filters, setFilters] = useState<Record<string, string>>({});
  const [page, setPage] = useState(1);
  const [data, setData] = useState<HistoryData | null>(null);
  const [error, setError] = useState(false);
  const [loading, setLoading] = useState(true);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let active = true;
    const params: Record<string, string | number> = { page };
    for (const [key, value] of Object.entries(filters)) if (value) params[key] = value;
    analyticsService.history(params).then((result) => {
      if (active) { setData(result); setLoading(false); }
    }).catch(() => {
      if (active) { setError(true); setLoading(false); }
    });
    return () => { active = false; };
  }, [filters, page, attempt]);

  function updateFilter(key: string, value: string) {
    setFilters((current) => ({ ...current, [key]: value }));
    setPage(1); setLoading(true); setError(false);
  }

  return <DashboardLayout>
    <div><h1 className="text-2xl font-extrabold">Interview History</h1><p className="text-sm text-slate-500">Browse your interviews, including unfinished sessions.</p></div>
    <Card className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
      {Object.entries(choices).map(([key, options]) => <label key={key} className="text-xs font-semibold capitalize">{key}
        <select value={filters[key] ?? ""} onChange={(e) => updateFilter(key, e.target.value)} className="mt-1 w-full rounded-lg border border-violet-200 bg-transparent p-2 text-sm dark:border-white/20">
          <option value="">All</option>{options.map((option) => <option key={option} value={option}>{option.replaceAll("_", " ")}</option>)}
        </select>
      </label>)}
      <label className="text-xs font-semibold">Completed date<input type="date" value={filters.date ?? ""} onChange={(e) => updateFilter("date", e.target.value)} className="mt-1 w-full rounded-lg border border-violet-200 bg-transparent p-2 text-sm dark:border-white/20" /></label>
    </Card>
    {loading ? <p role="status">Loading interview history...</p> : error ? <p role="alert">Could not load interview history. <button className="underline" onClick={() => { setError(false); setLoading(true); setAttempt(attempt + 1); }}>Try again</button></p> : data && <>
      <Card className="space-y-3">
        {data.interviews.length === 0 ? <p className="text-sm text-slate-500">No interviews match your filters.</p> : data.interviews.map((interview) => <div key={interview.id} className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-violet-100 p-3 text-sm dark:border-white/10">
          <div><p className="font-bold">{interview.custom_role || interview.role}</p><p className="text-xs text-slate-500">{interview.interview_mode} · {interview.category} · {interview.difficulty} · {interview.status.replaceAll("_", " ")}</p><p className="text-xs text-slate-500">{interview.completed_at ? `Completed ${formatDate(interview.completed_at)}` : interview.started_at ? `Started ${formatDate(interview.started_at)}` : "Not started"}</p></div>
          {interview.status === "COMPLETED" ? <Link className="text-sm font-semibold text-violet-600 underline" to={`/results/${interview.id}`}>View report</Link> : <Link className="text-sm font-semibold text-violet-600 underline" to={`/interview/room/${interview.id}`}>Open interview</Link>}
        </div>)}
      </Card>
      <div className="flex items-center justify-between gap-3"><Button variant="outline" disabled={page <= 1} onClick={() => { setLoading(true); setPage(page - 1); }}>Previous</Button><span className="text-sm">Page {data.page} of {Math.max(data.total_pages, 1)} · {data.total} interviews</span><Button variant="outline" disabled={page >= data.total_pages} onClick={() => { setLoading(true); setPage(page + 1); }}>Next</Button></div>
    </>}
  </DashboardLayout>;
}
