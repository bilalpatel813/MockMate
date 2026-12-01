import { useState } from "react";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import type { CandidateProfile } from "../../types/profile";
import type { ProfileUpdate } from "../../services/profileService";
import { errorMessage } from "../authentication/authService";

export function EditProfileForm({ profile, onSave }: { profile: CandidateProfile; onSave: (value: ProfileUpdate) => Promise<void> }) {
  const [draft, setDraft] = useState(profile);
  const [skills, setSkills] = useState(profile.skills.join(", "));
  const [projects, setProjects] = useState(JSON.stringify(profile.projects, null, 2));
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(""); setSaved(false);
    let parsed: unknown;
    try { parsed = JSON.parse(projects); }
    catch { setError("Projects must be a valid JSON array of objects."); return; }
    if (!Array.isArray(parsed) || parsed.some((item) => !item || typeof item !== "object" || Array.isArray(item))) {
      setError("Projects must be a JSON array of objects."); return;
    }
    setBusy(true);
    try {
      await onSave({ phone: draft.phone, bio: draft.bio, education: draft.education, college: draft.college,
        graduation_year: draft.graduation_year, experience_level: draft.experience_level,
        skills: skills.split(",").map((s) => s.trim()).filter(Boolean), projects: parsed });
      setSaved(true);
    } catch (err) { setError(errorMessage(err)); }
    finally { setBusy(false); }
  };

  return <Card><form onSubmit={handleSubmit} className="space-y-4">
    <h2 className="text-lg font-bold">Edit Profile</h2>
    <Input label="Phone" aria-label="Phone" maxLength={30} value={draft.phone} onChange={(e) => setDraft({ ...draft, phone: e.target.value })} />
    <label className="block text-sm font-semibold">Bio<textarea className="mt-1 w-full rounded-xl border border-violet-200 bg-transparent p-3" maxLength={5000} value={draft.bio} onChange={(e) => setDraft({ ...draft, bio: e.target.value })} /></label>
    <Input label="Education" aria-label="Education" maxLength={255} value={draft.education} onChange={(e) => setDraft({ ...draft, education: e.target.value })} />
    <Input label="College" aria-label="College" maxLength={255} value={draft.college} onChange={(e) => setDraft({ ...draft, college: e.target.value })} />
    <Input label="Graduation year" aria-label="Graduation year" type="number" min={1900} max={new Date().getFullYear() + 10} value={draft.graduation_year ?? ""} onChange={(e) => setDraft({ ...draft, graduation_year: e.target.value ? Number(e.target.value) : null })} />
    <label className="block text-sm font-semibold">Experience level<select className="mt-1 block w-full rounded-xl border border-violet-200 bg-white p-3 text-slate-900 dark:bg-[#080614] dark:text-white" value={draft.experience_level} onChange={(e) => setDraft({ ...draft, experience_level: e.target.value as CandidateProfile["experience_level"] })}><option value="fresher">Fresher</option><option value="experienced">Experienced</option></select></label>
    <Input label="Skills (comma-separated)" aria-label="Skills (comma-separated)" value={skills} onChange={(e) => setSkills(e.target.value)} />
    <label className="block text-sm font-semibold">Projects (JSON array of objects)<textarea className="mt-1 block w-full rounded-xl border border-violet-200 bg-transparent p-3 font-mono text-xs" rows={5} value={projects} onChange={(e) => setProjects(e.target.value)} /></label>
    {error && <p role="alert" className="text-sm text-rose-600">{error}</p>}
    {saved && <p role="status" className="text-sm text-emerald-600">Profile saved.</p>}
    <Button type="submit" disabled={busy}>{busy ? "Saving..." : "Save Profile"}</Button>
  </form></Card>;
}
