import { api } from "../lib/api";
import type { Resume } from "../types/resume";

export const resumeService = {
  async upload(file: File) {
    const form = new FormData();
    form.append("file", file);
    return (await api.post<Resume>("/resumes/upload/", form)).data;
  },
  async analyze(id: string) {
    return (await api.post<Resume>(`/resumes/${encodeURIComponent(id)}/analyze/`)).data;
  },
  async getAnalysis(id: string) {
    return (await api.get<Resume>(`/resumes/${encodeURIComponent(id)}/analysis/`)).data;
  },
};
