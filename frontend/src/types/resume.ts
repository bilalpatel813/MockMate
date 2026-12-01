export interface ResumeAnalysisResult {
  id: string;
  summary: string;
  skills: string[];
  education: string[];
  experience: string[];
  projects: string[];
  strengths: string[];
  missing_skills: string[];
  suggested_topics: string[];
  analysis_status: "pending" | "processing" | "completed" | "failed";
  error_code: string;
}

export interface Resume {
  id: string;
  processing_status: "pending" | "processing" | "completed" | "failed";
  uploaded_at: string;
  analysis: ResumeAnalysisResult | null;
}
