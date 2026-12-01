import { Navigate, Route, Routes } from "react-router-dom";
import { ProtectedRoute } from "./ProtectedRoute";
import { LandingPage } from "../features/landing/LandingPage";
import { LoginPage } from "../features/authentication/LoginPage";
import { RegisterPage } from "../features/authentication/RegisterPage";
import { ForgotPasswordPage } from "../features/authentication/ForgotPasswordPage";
import { ResetPasswordPage } from "../features/authentication/ResetPasswordPage";
import { InterviewSetupPage } from "../features/interview/InterviewSetupPage";
import { InterviewRoom } from "../features/interview/InterviewRoom";
import { ResultsPage } from "../features/results/ResultsPage";
import { DashboardPage } from "../features/dashboard/DashboardPage";
import { HistoryPage } from "../features/dashboard/HistoryPage";
import { ProfilePage } from "../features/profile/ProfilePage";
import { ResumeAnalysis } from "../features/resume/ResumeAnalysis";

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/reset-password" element={<ResetPasswordPage />} />

      <Route path="/interview/setup" element={<InterviewSetupPage />} />
      <Route path="/interview/room/:sessionId" element={<InterviewRoom />} />
      <Route path="/results/:sessionId" element={<ResultsPage />} />
      <Route path="/results" element={<ResultsPage />} />

      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <DashboardPage />
          </ProtectedRoute>
        }
      />
      <Route path="/history" element={<ProtectedRoute><HistoryPage /></ProtectedRoute>} />
      <Route
        path="/profile"
        element={
          <ProtectedRoute>
            <ProfilePage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/resume"
        element={
          <ProtectedRoute>
            <ResumeAnalysis />
          </ProtectedRoute>
        }
      />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
