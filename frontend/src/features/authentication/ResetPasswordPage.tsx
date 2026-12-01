import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Logo } from "../../components/common/Logo";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { Input } from "../../components/ui/Input";
import { authService } from "./authService";

export function ResetPasswordPage() {
  const navigate = useNavigate();
  const [password, setPassword] = useState("");
  const [done, setDone] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    authService.confirmPasswordReset();
    setDone(true);
    setTimeout(() => navigate("/login"), 1200);
  };

  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex items-center justify-center p-4">
      <Card className="w-full max-w-md p-7 space-y-5">
        <Logo />
        <div>
          <h1 className="text-xl font-bold">Choose a New Password</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
            Set a strong password for your MockMate account.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            type="password"
            label="New Password"
            required
            minLength={6}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
          />
          <Button type="submit" className="w-full">
            Update Password
          </Button>
        </form>

        {done && (
          <p className="text-xs text-emerald-600 dark:text-emerald-400 font-medium">
            Password updated! Redirecting to login...
          </p>
        )}

        <div className="text-xs">
          <Link to="/login" className="text-violet-600 dark:text-violet-400 hover:underline">
            ← Back to Login
          </Link>
        </div>
      </Card>
    </div>
  );
}

export default ResetPasswordPage;