import { Card } from "../../components/ui/Card";
import { Badge } from "../../components/ui/Badge";
import type { Question } from "../../services/interviewService";

export function QuestionCard({ question }: { question: Question }) {
  return (
    <Card className="space-y-2.5">
      <Badge>{question.question_type === "MCQ" ? "Multiple choice" : "Text"}</Badge>
      <h2 className="text-lg font-bold leading-snug">{question.question_text}</h2>
    </Card>
  );
}
