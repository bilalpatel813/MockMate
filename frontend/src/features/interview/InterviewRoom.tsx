import { useMemo, useState } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
import { PublicNavbar } from "../../components/layout/PublicNavbar";
import { PublicFooter } from "../../components/layout/PublicFooter";
import { Button } from "../../components/ui/Button";
import { InterviewProgress } from "./InterviewProgress";
import { QuestionCard } from "./QuestionCard";
import { MCQQuestion } from "./MCQQuestion";
import { TextAnswer } from "./TextAnswer";
import { VoiceAnswer } from "./VoiceAnswer";
import { AnswerFeedback } from "./AnswerFeedback";
import { interviewService } from "../../services/interviewService";
import { reportService } from "../../services/reportService";
import type { AnswerEvaluation, InterviewConfig } from "../../types/interview";
import { DEFAULT_QUESTION_COUNT, TARGET_ROLES } from "../../utils/constants";

export function InterviewRoom() {
  const { sessionId } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const state = (location.state as { config?: InterviewConfig } | null) ?? {};

  const config: InterviewConfig = state.config ?? {
    role: TARGET_ROLES[0],
    experience: "Entry-Level",
    mode: "text",
    questionCount: DEFAULT_QUESTION_COUNT,
  };

  const questions = useMemo(() => interviewService.getQuestions(config), [config]);
  const [index, setIndex] = useState(0);
  const [answer, setAnswer] = useState("");
  const [currentEval, setCurrentEval] = useState<AnswerEvaluation | null>(null);
  const [evaluations, setEvaluations] = useState<AnswerEvaluation[]>([]);

  const activeQuestion = questions[index] ?? questions[0];
  const isLast = index >= questions.length - 1;

  const handleSubmitAnswer = () => {
    const ev = interviewService.evaluateAnswer(activeQuestion, answer);
    setCurrentEval(ev);
    setEvaluations((prev) => {
      const filtered = prev.filter((item) => item.questionId !== ev.questionId);
      return [...filtered, ev];
    });
  };

  const handleNextOrFinish = () => {
    const finalList = currentEval
      ? evaluations
      : [...evaluations, interviewService.evaluateAnswer(activeQuestion, answer)];

    if (!isLast) {
      setIndex((prev) => prev + 1);
      setAnswer("");
      setCurrentEval(null);
      return;
    }

    const avg =
      finalList.length > 0
        ? Math.round(
            finalList.reduce((sum, item) => sum + item.score, 0) / finalList.length
          )
        : 75;

    const id = sessionId || `session-${Date.now()}`;
    const report = {
      sessionId: id,
      createdAt: new Date().toISOString(),
      config,
      overallScore: avg,
      categoryScores: [
        { category: "Technical Clarity", score: avg },
        { category: "Communication", score: Math.min(95, avg + 4) },
        { category: "Problem Solving", score: Math.max(40, avg - 3) },
      ],
      strengths: [
        "Completed the full interview session cleanly.",
        "Structured responses around core concepts.",
      ],
      weaknesses: [
        "Add more concrete examples and edge-case trade-offs.",
      ],
      roadmap: [
        "Practice 2 timed mock sessions per week.",
        "Review system design and error-handling patterns.",
      ],
      evaluations: finalList,
    };

    reportService.saveReport(report);
    navigate(`/results/${id}`, { state: { report } });
  };

  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex flex-col">
      <PublicNavbar />
      <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-8 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-violet-600 dark:text-violet-400">
              {config.role} · {config.experience} · {config.mode.toUpperCase()}
            </p>
            <h1 className="text-xl font-extrabold">Interview Room</h1>
          </div>
          <Button variant="outline" onClick={() => navigate("/interview/setup")}>
            Exit Session
          </Button>
        </div>

        <InterviewProgress current={index} total={questions.length} />
        <QuestionCard question={activeQuestion} />

        {config.mode === "mcq" && activeQuestion.options ? (
          <MCQQuestion
            options={activeQuestion.options}
            selected={answer}
            onSelect={setAnswer}
          />
        ) : config.mode === "voice" ? (
          <VoiceAnswer value={answer} onChange={setAnswer} />
        ) : (
          <TextAnswer value={answer} onChange={setAnswer} />
        )}

        <div className="flex flex-wrap items-center gap-3">
          <Button type="button" onClick={handleSubmitAnswer}>
            Evaluate Answer
          </Button>
          <Button type="button" variant="secondary" onClick={handleNextOrFinish}>
            {isLast ? "Finish & View Report" : "Next Question"}
          </Button>
        </div>

        {currentEval && <AnswerFeedback evaluation={currentEval} />}
      </main>
      <PublicFooter />
    </div>
  );
}

export default InterviewRoom;