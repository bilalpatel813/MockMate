import { api, ApiError } from "../../lib/api";
import type { User } from "../../types/user";

type Tokens = { access: string; refresh: string };

export function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    const details = error.details;
    const messages: string[] = [];
    const collect = (value: unknown) => {
      if (typeof value === "string") messages.push(value);
      else if (Array.isArray(value)) value.forEach(collect);
      else if (value && typeof value === "object") Object.values(value).forEach(collect);
    };
    collect(details);
    if (messages.length) return messages.join(" ");
    return error.message;
  }
  return "Something went wrong. Please try again.";
}

export const authService = {
  async register(email: string, password: string) {
    await api.post<User>("/auth/register/", { email, password });
  },
  async login(email: string, password: string) {
    const response = await api.post<Tokens>("/auth/login/", { email, password });
    return response.data;
  },
  async me() {
    const response = await api.get<User>("/auth/me/");
    return response.data;
  },
  async requestPasswordReset(email: string) {
    const response = await api.post<{ message: string }>("/auth/password-reset/", { email });
    return response.data.message;
  },
  async confirmPasswordReset(uid: string, token: string, new_password: string) {
    const response = await api.post<{ message: string }>("/auth/password-reset/confirm/", { uid, token, new_password });
    return response.data.message;
  },
};
