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