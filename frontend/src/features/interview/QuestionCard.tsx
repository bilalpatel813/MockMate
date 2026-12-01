import { Card } from "../../components/ui/Card";
import { Badge } from "../../components/ui/Badge";
import type { InterviewQuestion } from "../../types/interview";

export function QuestionCard({ question }: { question: InterviewQuestion }) {
  return (
    <Card className="space-y-2.5">
      <Badge>{question.category}</Badge>
      <h2 className="text-lg font-bold leading-snug">{question.prompt}</h2>
    </Card>
  );
}