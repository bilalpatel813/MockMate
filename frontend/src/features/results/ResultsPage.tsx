import { useLocation, useNavigate, useParams } from "react-router-dom";
import { PublicNavbar } from "../../components/layout/PublicNavbar";
import { PublicFooter } from "../../components/layout/PublicFooter";
import { Button } from "../../components/ui/Button";
import { OverallScore } from "./OverallScore";
import { CategoryScores } from "./CategoryScores";
import { StrengthsAndWeaknesses } from "./StrengthsAndWeaknesses";
import { AnswerReview } from "./AnswerReview";
import { LearningRoadmap } from "./LearningRoadmap";
import { reportService } from "../../services/reportService";
import type { InterviewReport } from "../../types/report";

export function ResultsPage() {
  const { sessionId } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const stateReport = (location.state as { report?: InterviewReport } | null)?.report;
  const savedReport = sessionId ? reportService.getReportById(sessionId) : undefined;
  const report = stateReport ?? savedReport ?? reportService.getAllReports()[0];

  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex flex-col">
      <PublicNavbar />
      <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-8 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-extrabold">Interview Performance Report</h1>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Session ID: {report?.sessionId ?? sessionId ?? "latest"}
            </p>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => navigate("/dashboard")}>
              Dashboard
            </Button>
            <Button onClick={() => navigate("/interview/setup")}>Practice Again</Button>
          </div>
        </div>

        {!report ? (
          <p className="text-sm text-slate-600 dark:text-slate-400">
            No report found yet. Complete a mock interview to generate your report.
          </p>
        ) : (
          <>
            <OverallScore score={report.overallScore} role={report.config.role} />
            <CategoryScores items={report.categoryScores} />
            <StrengthsAndWeaknesses
              strengths={report.strengths}
              weaknesses={report.weaknesses}
            />
            <AnswerReview evaluations={report.evaluations} />
            <LearningRoadmap steps={report.roadmap} />
          </>
        )}
      </main>
      <PublicFooter />
    </div>
  );
}

export default ResultsPage;