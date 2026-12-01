import { useState } from "react";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import type { UserProfile } from "../../types/profile";

export function EditProfileForm({
  profile,
  onSave,
}: {
  profile: UserProfile;
  onSave: (updated: UserProfile) => void;
}) {
  const [fullName, setFullName] = useState(profile.fullName);
  const [headline, setHeadline] = useState(profile.headline);
  const [location, setLocation] = useState(profile.location);
  const [skillsText, setSkillsText] = useState(profile.skills.join(", "));

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSave({
      ...profile,
      fullName: fullName.trim() || profile.fullName,
      headline: headline.trim(),
      location: location.trim(),
      skills: skillsText
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
    });
  };

  return (
    <Card>
      <form onSubmit={handleSubmit} className="space-y-3.5">
        <h3 className="text-sm font-bold">Edit Profile</h3>
        <Input
          label="Full Name"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
        />
        <Input
          label="Headline"
          value={headline}
          onChange={(e) => setHeadline(e.target.value)}
        />
        <Input
          label="Location"
          value={location}
          onChange={(e) => setLocation(e.target.value)}
        />
        <Input
          label="Skills (comma-separated)"
          value={skillsText}
          onChange={(e) => setSkillsText(e.target.value)}
        />
        <Button type="submit">Save Profile</Button>
      </form>
    </Card>
  );
}