import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { DashboardLayout } from "../../components/layout/DashboardLayout";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";
import { profileService } from "../../services/profileService";
import type { CandidateProfile } from "../../types/profile";
import { useAuth } from "../../hooks/useAuth";
import { errorMessage } from "../authentication/authService";
import { EditProfileForm } from "./EditProfileForm";

export function ProfilePage() {
  const [profile, setProfile] = useState<CandidateProfile | null>(null);
  const [error, setError] = useState("");
  const [image, setImage] = useState<string | null>(null);
  const [imageVersion, setImageVersion] = useState(0);
  const [busy, setBusy] = useState(false);
  const { user } = useAuth();

  useEffect(() => {
    let active = true;
    profileService.getProfile().then((value) => { if (active) setProfile(value); }).catch((err: unknown) => { if (active) setError(errorMessage(err)); });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!profile?.profile_image) return;
    let active = true;
    let url: string | undefined;
    profileService.getImage().then((blob) => {
      if (active) { url = URL.createObjectURL(blob); setImage(url); }
    }).catch((err: unknown) => { if (active) setError(errorMessage(err)); });
    return () => { active = false; if (url) URL.revokeObjectURL(url); };
  }, [profile?.profile_image, imageVersion]);

  const updateImage = async (file: File | null) => {
    setBusy(true); setError("");
    try {
      const updated = await profileService.setImage(file);
      setImage(null); setProfile(updated); setImageVersion((v) => v + 1);
    } catch (err) { setError(errorMessage(err)); }
    finally { setBusy(false); }
  };

  return <DashboardLayout><div className="space-y-5">
    <h1 className="text-2xl font-extrabold">Your Profile</h1>
    {error && <p role="alert" className="text-sm text-rose-600">{error}</p>}
    {!profile && !error && <p role="status">Loading profile...</p>}
    {profile && <>
      <Card className="space-y-3">
        <p className="font-semibold">{user?.email}</p>
        {image && <img src={image} alt="Profile" className="h-24 w-24 rounded-full object-cover" />}
        <label className="block text-sm">Profile image (up to 5 MiB)<input type="file" accept="image/*" disabled={busy} className="block mt-2 text-sm" onChange={(e) => { const file = e.target.files?.[0]; if (file) void updateImage(file); e.target.value = ""; }} /></label>
        {profile.profile_image && <Button variant="outline" disabled={busy} onClick={() => void updateImage(null)}>Remove image</Button>}
      </Card>
      <EditProfileForm profile={profile} onSave={async (value) => { setProfile(await profileService.saveProfile(value)); }} />
      <Card><Link className="text-violet-600 underline" to="/resume">Upload or analyze a resume</Link></Card>
    </>}
  </div></DashboardLayout>;
}

export default ProfilePage;
