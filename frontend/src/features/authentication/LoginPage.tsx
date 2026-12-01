import { Link, useLocation, useNavigate } from "react-router-dom";
import { Logo } from "../../components/common/Logo";
import { ThemeToggle } from "../../components/common/ThemeToggle";
import { Card } from "../../components/ui/Card";
import { AuthForm } from "./AuthForm";
import { useAuth } from "../../hooks/useAuth";

export function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();

  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex flex-col justify-between p-4">
      <div className="mx-auto flex w-full max-w-6xl items-center justify-between">
        <Link to="/">
          <Logo />
        </Link>
        <ThemeToggle />
      </div>

      <div className="mx-auto w-full max-w-md my-8">
        <Card className="p-7 space-y-5">
          <div>
            <h1 className="text-2xl font-extrabold">Login to MockMate</h1>
            <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
              Sign in to access your dashboard, interview history, and reports.
            </p>
          </div>

          {location.state?.registered && <p role="status" className="text-sm text-emerald-600">Account created. Please sign in.</p>}

          <AuthForm
            mode="login"
            submitLabel="Login"
            onSubmit={async ({ email, password }) => {
            await login(email, password);
            navigate("/dashboard");
             }}
            />
          <div className="flex items-center justify-between text-xs pt-2 border-t border-violet-100 dark:border-white/10">
            <Link to="/forgot-password" className="text-violet-600 dark:text-violet-400 hover:underline">
              Forgot password?
            </Link>
            <Link to="/register" className="font-semibold text-violet-600 dark:text-violet-400 hover:underline">
              Create an account
            </Link>
          </div>
        </Card>
      </div>

      <div className="text-center text-xs text-slate-500">
        <Link to="/" className="hover:underline">
          ← Back to Home
        </Link>
      </div>
    </div>
  );
}

export default LoginPage;
