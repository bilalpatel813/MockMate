import { api, ApiError } from "../lib/api";

export interface InterviewConfig {
  role: string;
  custom_role?: string;
  experience_level: string;
  interview_mode: "MCQ" | "TEXT";
  category: string;
  difficulty: string;
  total_questions: number;
  resume?: string | null;
}

export interface Interview extends InterviewConfig {
  id: string;
  status: "DRAFT" | "GENERATING" | "READY" | "IN_PROGRESS" | "COMPLETED";
  generation_status: "NOT_STARTED" | "PROCESSING" | "COMPLETED" | "FAILED";
  generation_error: string;
  question_count: number;
}

export interface Question {
  id: string;
  question_text: string;
  question_type: "MCQ" | "TEXT";
  options: { id: string; text: string }[];
  max_score: number;
  order: number;
}

export interface Evaluation {
  score: string;
  strengths: string[];
  weaknesses: string[];
  recommendations: string[];
}

const interviewPath = (id: string) => `/interviews/${encodeURIComponent(id)}/`;

export const interviewService = {
  async create(config: InterviewConfig) {
    return (await api.post<Interview>("/interviews/", config)).data;
  },
  async get(id: string) {
    return (await api.get<Interview>(interviewPath(id))).data;
  },
  async generate(id: string) {
    return (await api.post<Interview>(`${interviewPath(id)}generate/`)).data;
  },
  async start(id: string) {
    return (await api.post<Interview>(`${interviewPath(id)}start/`)).data;
  },
  async question(id: string) {
    return (await api.get<{ question: Question | null }>(`${interviewPath(id)}questions/`)).data.question;
  },
  async answer(id: string, questionId: string, answer: string) {
    return (await api.post<{ evaluation: Evaluation }>(`${interviewPath(id)}answers/`, {
      question_id: questionId, answer,
    })).data;
  },
  async complete(id: string) {
    await api.post(`${interviewPath(id)}complete/`);
  },
};

export function interviewError(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 401) return "Please sign in to continue your interview.";
    const details = error.details;
    if (details && typeof details === "object") {
      const messages = Object.entries(details).flatMap(([field, value]) => {
        const text = Array.isArray(value) ? value.join(" ") : typeof value === "string" ? value : "";
        return text ? [field === "detail" || field === "non_field_errors" ? text : `${field}: ${text}`] : [];
      });
      if (messages.length) return messages.join(" ");
    }
    if (error.status === 404) return "Interview not found or you do not have access to it.";
    if (!error.status) return "Could not reach the server. Please check your connection and retry.";
  }
  return "Something went wrong. Please try again.";
}
