import { Modal } from "../../components/ui/Modal";
import { Button } from "../../components/ui/Button";
import { useNavigate } from "react-router-dom";

export function DemoVideo({ open, onClose }: { open: boolean; onClose: () => void }) {
  const navigate = useNavigate();

  return (
    <Modal open={open} title="MockMate Walkthrough" onClose={onClose}>
      <div className="space-y-4 text-sm text-slate-600 dark:text-slate-300">
        <p>
          1. Pick your target role, experience level, and mode (Text, MCQ, or Voice).
        </p>
        <p>
          2. Answer questions step by step and review structured feedback after each response.
        </p>
        <p>
          3. Inspect your final score breakdown and follow the improvement roadmap.
        </p>
        <div className="pt-2 flex justify-end gap-2">
          <Button variant="outline" onClick={onClose}>
            Close
          </Button>
          <Button
            onClick={() => {
              onClose();
              navigate("/interview/setup");
            }}
          >
            Try Setup Now
          </Button>
        </div>
      </div>
    </Modal>
  );
}