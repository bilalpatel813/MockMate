export interface User {
  id: string;
  name: string;
  email: string;
  role?: "student" | "job_seeker";
}