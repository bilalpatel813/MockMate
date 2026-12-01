import { Card } from "../../components/ui/Card";
import { Badge } from "../../components/ui/Badge";

export function SkillsSection({ skills }: { skills: string[] }) {
  return (
    <Card className="space-y-2.5">
      <h3 className="text-sm font-bold">Skills</h3>
      <div className="flex flex-wrap gap-2">
        {skills.map((skill) => (
          <Badge key={skill}>{skill}</Badge>
        ))}
      </div>
    </Card>
  );
}