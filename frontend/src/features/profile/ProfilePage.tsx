import { useState } from "react";
import { DashboardLayout } from "../../components/layout/DashboardLayout";
import { profileService } from "../../services/profileService";
import type { UserProfile } from "../../types/profile";
import { PersonalInformation } from "./PersonalInformation";
import { SkillsSection } from "./SkillsSection";
import { EducationDetails } from "./EducationDetails";
import { ExperienceSection } from "./ExperienceSection";
import { ResumeSection } from "./ResumeSection";
import { EditProfileForm } from "./EditProfileForm";

export function ProfilePage() {
  const [profile, setProfile] = useState<UserProfile>(() => profileService.getProfile());
  const [savedNotice, setSavedNotice] = useState(false);

  const handleSave = (updated: UserProfile) => {
    profileService.saveProfile(updated);
    setProfile(updated);
    setSavedNotice(true);
    setTimeout(() => setSavedNotice(false), 2000);
  };

  return (
    <DashboardLayout>
      <div className="space-y-5">
        <PersonalInformation profile={profile} />
        <SkillsSection skills={profile.skills} />
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <EducationDetails items={profile.education} />
          <ExperienceSection items={profile.experience} />
        </div>
        <ResumeSection fileName={profile.resumeName} />
        <EditProfileForm profile={profile} onSave={handleSave} />
        {savedNotice && (
          <p className="text-xs font-semibold text-emerald-600 dark:text-emerald-400">
            Profile saved locally.
          </p>
        )}
      </div>
    </DashboardLayout>
  );
}

export default ProfilePage;