import { useState } from "react";
import { Mic, Square } from "lucide-react";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";

export function VoiceAnswer({
  value,
  onChange,
}: {
  value: string;
  onChange: (val: string) => void;
}) {
  const [listening, setListening] = useState(false);

  const toggleVoice = () => {
    const SpeechRecognitionCtor =
      (window as unknown as { SpeechRecognition?: new () => SpeechRecognitionLike })
        .SpeechRecognition ||
      (window as unknown as { webkitSpeechRecognition?: new () => SpeechRecognitionLike })
        .webkitSpeechRecognition;

    if (!SpeechRecognitionCtor) {
      setListening((prev) => !prev);
      return;
    }

    if (listening) {
      setListening(false);
      return;
    }

    const recognition = new SpeechRecognitionCtor();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    recognition.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript ?? "";
      if (transcript) {
        onChange(value ? `${value} ${transcript}` : transcript);
      }
      setListening(false);
    };
    recognition.onerror = () => setListening(false);
    recognition.onend = () => setListening(false);
    setListening(true);
    recognition.start();
  };

  return (
    <Card className="space-y-3">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-semibold text-slate-600 dark:text-slate-400">
          Speak aloud or edit transcript below
        </span>
        <Button type="button" variant="outline" onClick={toggleVoice}>
          {listening ? (
            <>
              <Square className="h-4 w-4 text-rose-500" />
              Stop Listening
            </>
          ) : (
            <>
              <Mic className="h-4 w-4 text-violet-600 dark:text-violet-400" />
              Start Voice Input
            </>
          )}
        </Button>
      </div>
      <textarea
        rows={4}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Spoken transcript appears here (you can also type directly)..."
        className="w-full rounded-xl border border-violet-200 bg-white p-3.5 text-sm text-slate-900 focus:border-violet-500 focus:outline-none dark:border-white/15 dark:bg-[#080614] dark:text-white"
      />
    </Card>
  );
}

interface SpeechRecognitionLike {
  lang: string;
  interimResults: boolean;
  start: () => void;
  onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
  onerror: () => void;
  onend: () => void;
}