import { api } from "../lib/api";

export interface HistoryInterview {
  id: string;
  role: string;
  custom_role: string;
  interview_mode: string;
  category: string;
  difficulty: string;
  status: string;
  started_at: string | null;
  completed_at: string | null;
}

export interface ScoredInterview extends HistoryInterview {
  percentage: number | null;
}

export interface DashboardData {
  total_completed_interviews: number;
  average_score: number | null;
  highest_score: number | null;
  latest_score: number | null;
  category_performance: { category: string; score: number; maximum_score: number; percentage: number }[];
  score_progression: ScoredInterview[];
  recent_interviews: ScoredInterview[];
}

export interface HistoryData {
  interviews: HistoryInterview[];
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
}

export interface PersistedReport {
  id: string;
  interview: string;
  overall_score: string;
  maximum_score: string;
  percentage: number;
  performance_level: string;
  category_scores: Record<string, { score: number; maximum_score: number; percentage: number }>;
  strengths: string[];
  weaknesses: string[];
  recommendations: string[];
  created_at: string;
}

export const analyticsService = {
  async dashboard() {
    const response = await api.get<DashboardData>("/reports/dashboard/");
    return response.data;
  },
  async history(params: Record<string, string | number>) {
    const response = await api.get<HistoryData>("/interviews/history/", { params });
    return response.data;
  },
  async results(id: string) {
    const response = await api.get<PersistedReport>(`/interviews/${encodeURIComponent(id)}/results/`);
    return response.data;
  },
};
