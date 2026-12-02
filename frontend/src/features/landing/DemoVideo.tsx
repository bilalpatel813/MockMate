import { Modal } from "../../components/ui/Modal";
import { Button } from "../../components/ui/Button";
import { useNavigate } from "react-router-dom";

export function DemoVideo({ open, onClose }: { open: boolean; onClose: () => void }) {
  const navigate = useNavigate();

  return (
    <Modal open={open} title="MockMate Walkthrough" onClose={onClose}>
      <div className="space-y-4 text-sm text-slate-600 dark:text-slate-300">
        <video
          src="/demo-interview.mp4"
          controls
          autoPlay
          playsInline
          className="max-h-[70vh] w-full rounded-xl bg-black"
        />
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