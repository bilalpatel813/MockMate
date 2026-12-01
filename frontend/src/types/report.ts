import type { AnswerEvaluation, InterviewConfig } from "./interview";

export interface InterviewReport {
  sessionId: string;
  createdAt: string;
  config: InterviewConfig;
  overallScore: number;
  categoryScores: { category: string; score: number }[];
  strengths: string[];
  weaknesses: string[];
  roadmap: string[];
  evaluations: AnswerEvaluation[];
}