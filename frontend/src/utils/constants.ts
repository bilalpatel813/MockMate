import type { ExperienceLevel, InterviewMode } from "../types/interview";

export const TARGET_ROLES: string[] = [
  "Full-Stack Developer",
  "Frontend Developer",
  "Backend Developer",
  "Data Structures & Algorithms",
  "AI / Python Developer",
  "HR & Behavioral",
];

export const EXPERIENCE_LEVELS: ExperienceLevel[] = [
  "Entry-Level",
  "Mid-Level",
  "Senior",
];

export const INTERVIEW_MODES: {
  id: InterviewMode;
  label: string;
  description: string;
}[] = [
  {
    id: "text",
    label: "Text Answer",
    description: "Write structured responses and get detailed feedback.",
  },
  {
    id: "mcq",
    label: "MCQ Practice",
    description: "Answer crisp multiple-choice technical questions.",
  },
  {
    id: "voice",
    label: "Voice Mode",
    description: "Speak answers aloud using browser speech recognition.",
  },
];

export const DEFAULT_QUESTION_COUNT = 5;