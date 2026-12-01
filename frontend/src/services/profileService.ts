import type { UserProfile } from "../types/profile";

const PROFILE_KEY = "mockmate_profile_v1";

const DEFAULT_PROFILE: UserProfile = {
  fullName: "Candidate",
  headline: "Computer Science Student · Full-Stack & AI",
  location: "Mumbai, Maharashtra",
  bio: "Practicing structured technical interviews, system design basics, and problem solving.",
  skills: ["TypeScript", "React", "Python", "SQL", "REST APIs"],
  education: [
    {
      id: "edu-1",
      degree: "B.Sc. in Computer Science",
      institution: "University / College",
      year: "2024 - 2027",
    },
  ],
  experience: [
    {
      id: "exp-1",
      title: "Software & Web Projects",
      company: "Academic & Personal Builds",
      duration: "2025 - Present",
      summary: "Built full-stack web apps, database schemas, and interactive UI workflows.",
    },
  ],
  resumeName: "resume_draft.pdf",
};

export const profileService = {
  getProfile(): UserProfile {
    try {
      const raw = localStorage.getItem(PROFILE_KEY);
      return raw ? (JSON.parse(raw) as UserProfile) : DEFAULT_PROFILE;
    } catch {
      return DEFAULT_PROFILE;
    }
  },
  saveProfile(profile: UserProfile): UserProfile {
    localStorage.setItem(PROFILE_KEY, JSON.stringify(profile));
    return profile;
  },
};