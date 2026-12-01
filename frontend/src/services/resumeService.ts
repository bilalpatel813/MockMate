import type { ResumeAnalysisResult } from "../types/resume";

export const resumeService = {
  analyzeResume(fileName: string, targetRole = "Full-Stack Developer"): ResumeAnalysisResult {
    const cleanName = fileName || "resume.pdf";
    return {
      atsScore: 82,
      summary: `Analyzed "${cleanName}" for ${targetRole}. Strong project foundations; add measurable impact metrics and role-specific keywords.`,
      matchedSkills: ["JavaScript / TypeScript", "React", "Git", "Problem Solving"],
      missingSkills: ["System Design Trade-offs", "Automated Testing", "Cloud Deployment"],
      suggestions: [
        "Quantify project outcomes (latency reduction, user flow improvements, or accuracy).",
        "Highlight database design and API error-handling experience.",
        "Keep bullet points action-verb led and concise.",
      ],
    };
  },
};