import { useEffect, useState } from "react";
import { DashboardLayout } from "../../components/layout/DashboardLayout";
import { useAuth } from "../../hooks/useAuth";
import { analyticsService } from "../../services/analyticsService";
import type { DashboardData } from "../../services/analyticsService";
import { WelcomeSection } from "./WelcomeSection";
import { QuickActions } from "./QuickActions";
import { PerformanceOverview } from "./PerformanceOverview";
import { RecentInterviews } from "./RecentInterviews";
import { SkillAnalytics } from "./SkillAnalytics";

export function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState(false);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let active = true;
    analyticsService.dashboard().then((result) => {
      if (active) setData(result);
    }).catch(() => {
      if (active) setError(true);
    });
    return () => { active = false; };
  }, [attempt]);

  return (
    <DashboardLayout>
      <WelcomeSection name={user?.name ?? "Candidate"} />
      <QuickActions />
      {error ? (
        <p role="alert">Could not load your dashboard. <button className="underline" onClick={() => { setError(false); setData(null); setAttempt(attempt + 1); }}>Try again</button></p>
      ) : !data ? <p role="status">Loading dashboard...</p> : <>
      <PerformanceOverview sessionsCount={data.total_completed_interviews} avgScore={data.average_score} highestScore={data.highest_score} />
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-7">
          <RecentInterviews interviews={data.recent_interviews} />
        </div>
        <div className="lg:col-span-5">
          <SkillAnalytics categories={data.category_performance} />
        </div>
      </div></>}
    </DashboardLayout>
  );
}

export default DashboardPage;
