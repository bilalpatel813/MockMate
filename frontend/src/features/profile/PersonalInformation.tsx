import { Card } from "../../components/ui/Card";
import type { UserProfile } from "../../types/profile";

export function PersonalInformation({ profile }: { profile: UserProfile }) {
  return (
    <Card className="space-y-1">
      <h2 className="text-lg font-extrabold">{profile.fullName}</h2>
      <p className="text-xs font-semibold text-violet-600 dark:text-violet-400">
        {profile.headline}
      </p>
      <p className="text-xs text-slate-500 dark:text-slate-400">{profile.location}</p>
      <p className="text-sm text-slate-700 dark:text-slate-300 pt-2">{profile.bio}</p>
    </Card>
  );
}