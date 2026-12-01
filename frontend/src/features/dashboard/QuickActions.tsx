import { useNavigate } from "react-router-dom";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";

export function QuickActions() {
  const navigate = useNavigate();

  return (
    <Card className="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h2 className="text-sm font-bold">Quick Actions</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Launch a new mock interview or analyze your resume.
        </p>
      </div>
      <div className="flex flex-wrap gap-2.5">
        <Button onClick={() => navigate("/interview/setup")}>Start Mock Interview</Button>
        <Button variant="outline" onClick={() => navigate("/resume")}>
          Analyze Resume
        </Button>
      </div>
    </Card>
  );
}