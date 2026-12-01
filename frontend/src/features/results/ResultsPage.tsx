import { useEffect, useState } from "react";
import { ApiError } from "../../lib/api";
import { Link, useNavigate, useParams } from "react-router-dom";
import { PublicNavbar } from "../../components/layout/PublicNavbar";
import { PublicFooter } from "../../components/layout/PublicFooter";
import { Button } from "../../components/ui/Button";
import { OverallScore } from "./OverallScore";
import { CategoryScores } from "./CategoryScores";
import { StrengthsAndWeaknesses } from "./StrengthsAndWeaknesses";
import { LearningRoadmap } from "./LearningRoadmap";
import { analyticsService } from "../../services/analyticsService";
import type { PersistedReport } from "../../services/analyticsService";

export function ResultsPage() {
  const { sessionId } = useParams();
  return <ReportContent key={sessionId} sessionId={sessionId} />;
}

function ReportContent({ sessionId }: { sessionId: string | undefined }) {
  const navigate = useNavigate();
  const [report, setReport] = useState<PersistedReport | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(Boolean(sessionId));
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (!sessionId) return;
    let active = true;
    analyticsService.results(sessionId).then((result) => {
      if (active) { setReport(result); setLoading(false); }
    }).catch((err: unknown) => {
      if (!active) return;
      const status = err instanceof ApiError ? err.status : undefined;
      setError(status === 401 ? "Please sign in to view this report." : status === 409 ? "This interview does not have a completed report yet." : status === 404 ? "This report was not found or is not available to your account." : "Could not load this report. Please try again.");
      setLoading(false);
    });
    return () => { active = false; };
  }, [sessionId, attempt]);

  const categories = report ? Object.entries(report.category_scores).map(([category, score]) => ({ category, score: score.percentage })) : [];
  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex flex-col">
      <PublicNavbar />
      <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-8 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div><h1 className="text-2xl font-extrabold">Interview Performance Report</h1>
            {sessionId && <p className="text-xs text-slate-500 dark:text-slate-400">Interview ID: {sessionId}</p>}
          </div>
          <div className="flex gap-2"><Button variant="outline" onClick={() => navigate("/dashboard")}>Dashboard</Button><Button onClick={() => navigate("/interview/setup")}>Practice Again</Button></div>
        </div>
        {!sessionId ? <p>No interview selected. <Link className="underline" to="/history">View interview history</Link>.</p> : loading ? <p role="status">Loading report...</p> : error ? <p role="alert">{error} <button className="underline" onClick={() => { setError(""); setReport(null); setLoading(true); setAttempt(attempt + 1); }}>Try again</button></p> : report && <>
          <OverallScore score={report.percentage} role={report.performance_level.replaceAll("_", " ")} />
          <p className="text-sm text-slate-600 dark:text-slate-400">Score: {report.overall_score} / {report.maximum_score}</p>
          {categories.length ? <CategoryScores items={categories} /> : <p>No category scores available.</p>}
          <StrengthsAndWeaknesses strengths={report.strengths} weaknesses={report.weaknesses} />
          <LearningRoadmap steps={report.recommendations} />
        </>}
      </main>
      <PublicFooter />
    </div>
  );
}

export default ResultsPage;
