export interface EducationItem {
  id: string;
  degree: string;
  institution: string;
  year: string;
}

export interface ExperienceItem {
  id: string;
  title: string;
  company: string;
  duration: string;
  summary: string;
}

export interface UserProfile {
  fullName: string;
  headline: string;
  location: string;
  bio: string;
  skills: string[];
  education: EducationItem[];
  experience: ExperienceItem[];
  resumeName?: string;
}

export interface CandidateProfile {
  id: string;
  user: string;
  phone: string;
  bio: string;
  education: string;
  college: string;
  graduation_year: number | null;
  skills: string[];
  experience_level: "fresher" | "experienced";
  projects: Record<string, unknown>[];
  profile_image: string | null;
}
