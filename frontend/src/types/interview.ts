export type ExperienceLevel = "Entry-Level" | "Mid-Level" | "Senior";
export type InterviewMode = "text" | "mcq" | "voice";

export interface InterviewQuestion {
  id: string;
  category: string;
  prompt: string;
  options?: string[];
  correctOption?: string;
}

export interface AnswerEvaluation {
  questionId: string;
  userAnswer: string;
  score: number;
  strengths: string[];
  improvements: string[];
  sampleAnswer: string;
}

export interface InterviewConfig {
  role: string;
  experience: ExperienceLevel;
  mode: InterviewMode;
  questionCount: number;
  useResume?: boolean;
}