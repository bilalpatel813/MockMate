import { api } from "../lib/api";
import type { CandidateProfile } from "../types/profile";

export type ProfileUpdate = Partial<Pick<CandidateProfile, "phone" | "bio" | "education" | "college" | "graduation_year" | "skills" | "experience_level" | "projects">>;

export const profileService = {
  async getProfile() {
    return (await api.get<CandidateProfile>("/profiles/me/")).data;
  },
  async saveProfile(profile: ProfileUpdate) {
    return (await api.patch<CandidateProfile>("/profiles/me/", profile)).data;
  },
  async setImage(file: File | null) {
    if (!file) return (await api.patch<CandidateProfile>("/profiles/me/", { profile_image: null })).data;
    const form = new FormData();
    form.append("profile_image", file);
    return (await api.patch<CandidateProfile>("/profiles/me/", form)).data;
  },
  async getImage() {
    return (await api.get<Blob>("/profiles/me/image/", { responseType: "blob" })).data;
  },
};
