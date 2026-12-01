import { useState } from "react";
import { interviewService } from "../services/interviewService";
import type { InterviewConfig } from "../types/interview";

export function useInterview(config: InterviewConfig) {
  const [questions] = useState(() => interviewService.getQuestions(config));
  return { questions };
}