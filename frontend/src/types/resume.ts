export interface ResumeAnalysisResult {
  atsScore: number;
  summary: string;
  matchedSkills: string[];
  missingSkills: string[];
  suggestions: string[];
}