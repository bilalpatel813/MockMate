import { Link, useNavigate } from "react-router-dom";
import { Logo } from "../../components/common/Logo";
import { ThemeToggle } from "../../components/common/ThemeToggle";
import { Card } from "../../components/ui/Card";
import { AuthForm } from "./AuthForm";
import { useAuth } from "../../hooks/useAuth";

export function RegisterPage() {
  const navigate = useNavigate();
  const { register } = useAuth();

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
            <h1 className="text-2xl font-extrabold">Create Your Account</h1>
            <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
              Start practicing structured role-based mock interviews.
            </p>
          </div>

          <AuthForm
            mode="register"
            submitLabel="Create Account"
            onSubmit={async ({ email, password }) => {
              await register(email, password);
              navigate("/login", { state: { registered: true } });
            }}
          />

          <div className="text-center text-xs pt-2 border-t border-violet-100 dark:border-white/10">
            Already have an account?{" "}
            <Link to="/login" className="font-semibold text-violet-600 dark:text-violet-400 hover:underline">
              Login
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

export default RegisterPage;
