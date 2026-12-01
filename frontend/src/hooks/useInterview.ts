
import { useCallback, useEffect, useState } from "react";
import {
  interviewService,
  interviewError,
} from "../services/interviewService";
import type { Question } from "../services/interviewService";

export function useInterview(interviewId: string | undefined) {
  const [question, setQuestion] = useState<Question | null>(null);
  const [loading, setLoading] = useState(Boolean(interviewId));
  const [error, setError] = useState<string | null>(null);

  const refreshQuestion = useCallback(async () => {
    if (!interviewId) {
      setQuestion(null);
      setLoading(false);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const result = await interviewService.question(interviewId);
      setQuestion(result);
    } catch (err) {
      setError(interviewError(err));
    } finally {
      setLoading(false);
    }
  }, [interviewId]);

  useEffect(() => {
    void refreshQuestion();
  }, [refreshQuestion]);

  return {
    question,
    loading,
    error,
    refreshQuestion,
  };
}
