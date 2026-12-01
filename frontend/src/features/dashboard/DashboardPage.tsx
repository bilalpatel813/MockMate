import { DashboardLayout } from "../../components/layout/DashboardLayout";
import { useAuth } from "../../hooks/useAuth";
import { reportService } from "../../services/reportService";
import { WelcomeSection } from "./WelcomeSection";
import { QuickActions } from "./QuickActions";
import { PerformanceOverview } from "./PerformanceOverview";
import { RecentInterviews } from "./RecentInterviews";
import { SkillAnalytics } from "./SkillAnalytics";

export function DashboardPage() {
  const { user } = useAuth();
  const reports = reportService.getAllReports();
  const avgScore =
    reports.length > 0
      ? Math.round(reports.reduce((acc, r) => acc + r.overallScore, 0) / reports.length)
      : 0;

  return (
    <DashboardLayout>
      <WelcomeSection name={user?.name ?? "Candidate"} />
      <QuickActions />
      <PerformanceOverview sessionsCount={reports.length} avgScore={avgScore} />
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-7">
          <RecentInterviews reports={reports} />
        </div>
        <div className="lg:col-span-5">
          <SkillAnalytics />
        </div>
      </div>
    </DashboardLayout>
  );
}

export default DashboardPage;