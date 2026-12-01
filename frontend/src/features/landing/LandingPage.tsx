import { useState } from "react";
import { PublicNavbar } from "../../components/layout/PublicNavbar";
import { PublicFooter } from "../../components/layout/PublicFooter";
import { HeroSection } from "./HeroSection";
import { DemoVideo } from "./DemoVideo";
import { FeaturesSection } from "./FeaturesSection";
import { HowItWorks } from "./HowItWorks";
import { WhyMockMate } from "./WhyMockMate";
import { FAQSection } from "./FAQSection";
import { FinalCTA } from "./FinalCTA";

export function LandingPage() {
  const [demoOpen, setDemoOpen] = useState(false);

  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex flex-col">
      <PublicNavbar />
      <main className="flex-1">
        <HeroSection onWatchDemo={() => setDemoOpen(true)} />
        <FeaturesSection />
        <HowItWorks />
        <WhyMockMate />
        <FAQSection />
        <FinalCTA />
      </main>
      <PublicFooter />
      <DemoVideo open={demoOpen} onClose={() => setDemoOpen(false)} />
    </div>
  );
}

export default LandingPage;