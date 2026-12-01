import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { PublicNavbar } from "../../components/layout/PublicNavbar";
import { PublicFooter } from "../../components/layout/PublicFooter";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { InterviewProgress } from "./InterviewProgress";
import { QuestionCard } from "./QuestionCard";
import { MCQQuestion } from "./MCQQuestion";
import { TextAnswer } from "./TextAnswer";
import { AnswerFeedback } from "./AnswerFeedback";
import { interviewError, interviewService } from "../../services/interviewService";
import type { Evaluation, Interview, Question } from "../../services/interviewService";

const generationErrors: Record<string, string> = {
  not_configured: "Question generation is not configured on the server.",
  invalid_response: "The question provider returned an invalid response.",
  timeout: "Question generation timed out.",
  quota_exceeded: "The question provider's quota has been exceeded.",
  provider_error: "The question provider is unavailable.",
  persistence_error: "The generated questions could not be saved.",
};

export function InterviewRoom() {
  const { sessionId } = useParams();
  const navigate = useNavigate();
  const [interview, setInterview] = useState<Interview | null>(null);
  const [question, setQuestion] = useState<Question | null | undefined>(undefined);
  const [answer, setAnswer] = useState("");
  const [evaluation, setEvaluation] = useState<Evaluation | null>(null);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    if (!sessionId) return;
    async function load() {
      try {
        const current = await interviewService.get(sessionId!);
        const next = current.status === "IN_PROGRESS" ? await interviewService.question(sessionId!) : undefined;
        if (active) { setInterview(current); setQuestion(next); setError(""); }
      } catch (err) {
        if (active) setError(interviewError(err));
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => { active = false; };
  }, [sessionId]);

  useEffect(() => {
    if (!sessionId || interview?.status !== "GENERATING") return;
    let active = true;
    const timer = window.setInterval(() => {
      void interviewService.get(sessionId).then((current) => {
        if (active) setInterview(current);
      }).catch((err: unknown) => { if (active) setError(interviewError(err)); });
    }, 5000);
    return () => { active = false; window.clearInterval(timer); };
  }, [sessionId, interview?.status]);

  async function run(action: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setError("");
    try { await action(); } catch (err) { setError(interviewError(err)); } finally { setBusy(false); }
  }

  async function refresh() {
    if (!sessionId) return;
    const current = await interviewService.get(sessionId);
    setInterview(current);
    if (current.status === "IN_PROGRESS") {
      const next = await interviewService.question(sessionId);
      if (next?.id !== question?.id) { setAnswer(""); setEvaluation(null); }
      setQuestion(next);
    }
  }

  async function nextQuestion() {
    if (!sessionId) return;
    const next = await interviewService.question(sessionId);
    setQuestion(next);
    setAnswer("");
    setEvaluation(null);
  }

  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex flex-col">
      <PublicNavbar />
      <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-8 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            {interview && <p className="text-xs font-bold uppercase tracking-wider text-violet-600 dark:text-violet-400">{interview.custom_role || interview.role} · {interview.experience_level} · {interview.interview_mode}</p>}
            <h1 className="text-xl font-extrabold">Interview Room</h1>
          </div>
          <Button variant="outline" onClick={() => navigate("/interview/setup")}>Exit Session</Button>
        </div>
        {loading && <p role="status">Loading interview...</p>}
        {error && <p role="alert" className="text-sm text-red-600 dark:text-red-400">{error}</p>}
        {!loading && !interview && <Button disabled={busy} onClick={() => void run(refresh)}>Retry loading</Button>}
        {error && interview && <Button variant="outline" disabled={busy} onClick={() => void run(refresh)}>Refresh interview state</Button>}
        {interview?.status === "DRAFT" && <Card className="space-y-4">
          <h2 className="font-bold">Generate your questions</h2>
          <p className="text-sm text-slate-600 dark:text-slate-400">Your profile and interview settings will be sent to the AI provider. Generation may take a moment.</p>
          {interview.generation_status === "FAILED" && <p role="alert" className="text-sm text-red-600 dark:text-red-400">{generationErrors[interview.generation_error] || "Question generation failed."} You can retry.</p>}
          <Button disabled={busy} onClick={() => void run(async () => setInterview(await interviewService.generate(sessionId!)))}>{busy ? "Generating..." : interview.generation_status === "FAILED" ? "Retry generation" : "Generate Questions"}</Button>
        </Card>}
        {interview?.status === "GENERATING" && <Card className="space-y-3">
          <p role="status">Question generation is in progress. This page checks for updates automatically.</p>
          <p className="text-sm text-slate-600 dark:text-slate-400">If generation gets stuck, retrying can recover a stale attempt.</p>
          <Button disabled={busy} onClick={() => void run(async () => setInterview(await interviewService.generate(sessionId!)))}>{busy ? "Checking..." : "Retry generation"}</Button>
        </Card>}
        {interview?.status === "READY" && <Card className="space-y-3">
          <h2 className="font-bold">Your interview is ready</h2>
          <p className="text-sm">{interview.question_count} questions generated. Start when you are ready.</p>
          <Button disabled={busy} onClick={() => void run(async () => {
            const current = await interviewService.start(sessionId!);
            setInterview(current);
            setQuestion(await interviewService.question(sessionId!));
          })}>{busy ? "Starting..." : "Start Interview"}</Button>
        </Card>}
        {interview?.status === "IN_PROGRESS" && <>
          {question === undefined && <Button disabled={busy} onClick={() => void run(nextQuestion)}>Load question</Button>}
          {question && <>
            <InterviewProgress current={question.order - 1} total={interview.total_questions} />
            <QuestionCard question={question} />
            {!evaluation && <>
              {question.question_type === "MCQ" ? <MCQQuestion options={question.options} selected={answer} onSelect={setAnswer} disabled={busy} /> : <TextAnswer value={answer} onChange={setAnswer} disabled={busy} />}
              <Button disabled={busy || !answer.trim() || answer.length > 20000} onClick={() => void run(async () => {
                const result = await interviewService.answer(sessionId!, question.id, answer.trim());
                setEvaluation(result.evaluation);
              })}>{busy ? "Submitting..." : "Submit Answer"}</Button>
              <p className="text-xs text-slate-600 dark:text-slate-400">Text answers are sent to the AI provider for evaluation. Maximum 20,000 characters.</p>
            </>}
            {evaluation && <>
              <AnswerFeedback evaluation={evaluation} maxScore={question.max_score} />
              <Button disabled={busy} onClick={() => void run(nextQuestion)}>{busy ? "Loading..." : "Continue"}</Button>
            </>}
          </>}
          {question === null && <Card className="space-y-3">
            <h2 className="font-bold">All questions answered</h2>
            <Button disabled={busy} onClick={() => void run(async () => {
              await interviewService.complete(sessionId!);
              navigate(`/results/${sessionId}`);
            })}>{busy ? "Completing..." : "Complete & View Results"}</Button>
          </Card>}
        </>}
        {interview?.status === "COMPLETED" && <Card className="space-y-3"><p>This interview is complete.</p><Button onClick={() => navigate(`/results/${sessionId}`)}>View Results</Button></Card>}
      </main>
      <PublicFooter />
    </div>
  );
}

export default InterviewRoom;
