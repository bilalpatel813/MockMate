import type { ReactNode } from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

export function ProtectedRoute({ children }: { children: ReactNode }) {
  const { isAuthenticated, loading, sessionError } = useAuth();
  if (loading) return <p role="status" className="p-6">Checking your session...</p>;
  if (sessionError) return <div role="alert" className="p-6">Unable to check your session. <button className="underline" onClick={() => window.location.reload()}>Try again</button></div>;
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}
