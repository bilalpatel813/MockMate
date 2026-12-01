export const authService = {
  requestPasswordReset(email: string): { ok: boolean; message: string } {
    return {
      ok: true,
      message: `Password reset instructions sent to ${email}.`,
    };
  },
  confirmPasswordReset(): { ok: boolean; message: string } {
    return {
      ok: true,
      message: "Your password has been updated. You can now sign in.",
    };
  },
};