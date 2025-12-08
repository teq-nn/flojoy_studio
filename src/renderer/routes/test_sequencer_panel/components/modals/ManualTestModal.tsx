import { Dialog, DialogContent } from "@/renderer/components/ui/dialog";
import { Button } from "@/renderer/components/ui/button";
import { Input } from "@/renderer/components/ui/input";
import { useSequencerStore } from "@/renderer/stores/sequencer";
import { useShallow } from "zustand/react/shallow";
import { useState } from "react";
import { useTestSequencerWS } from "@/renderer/context/testSequencerWS.context";

export const ManualTestModal = () => {
  const {
    manualPromptOpen,
    manualPromptTestId,
    manualPromptUnit,
    manualPromptMode,
    manualPromptRequireCommentOnFail,
    manualPromptText,
    closeManualPrompt,
  } = useSequencerStore(
    useShallow((s) => ({
      manualPromptOpen: s.manualPromptOpen,
      manualPromptTestId: s.manualPromptTestId,
      manualPromptUnit: s.manualPromptUnit,
      manualPromptMode: s.manualPromptMode,
      manualPromptRequireCommentOnFail: s.manualPromptRequireCommentOnFail,
      manualPromptText: s.manualPromptText,
      closeManualPrompt: s.closeManualPrompt,
    })),
  );
  const { tSSendJsonMessage } = useTestSequencerWS();

  const [passResult, setPassResult] = useState<boolean | null>(null);
  const [value, setValue] = useState<string>("");
  const [unit, setUnit] = useState<string>(manualPromptUnit || "");
  const [comment, setComment] = useState<string>("");

  type ManualResultPayload = {
    testId: string;
    pass?: boolean;
    value?: number;
    unit?: string;
    error?: string;
  };

  const onSubmit = () => {
    if (!manualPromptTestId) return;
    const payload: ManualResultPayload = { testId: manualPromptTestId };
    if (manualPromptMode === "value") {
      if (value !== "") payload.value = Number(value);
      if (unit !== "") payload.unit = unit;
    } else {
      if (passResult === null) return; // must choose pass/fail
      payload.pass = passResult;
      if (
        !passResult &&
        manualPromptRequireCommentOnFail &&
        comment.trim() === ""
      ) {
        return; // require comment on fail
      }
      if (comment.trim() !== "") payload.error = comment.trim();
    }
    tSSendJsonMessage({ event: "manual_result", data: payload });
    closeManualPrompt();
    // reset local
    setPassResult(null);
    setValue("");
    setUnit(manualPromptUnit || "");
    setComment("");
  };

  return (
    <Dialog
      open={manualPromptOpen}
      onOpenChange={(o) => !o && closeManualPrompt()}
    >
      <DialogContent>
        <h2 className="text-lg font-bold text-accent1">Manual Test Input</h2>
        {manualPromptText && (
          <p className="text-xs text-muted-foreground">{manualPromptText}</p>
        )}
        {manualPromptMode !== "value" && (
          <div className="mt-2 flex items-center gap-2">
            <Button
              variant={passResult === true ? "default" : "outline"}
              className={
                passResult === true
                  ? "border-green-700 bg-green-600 text-white hover:bg-green-700"
                  : "border-green-600 text-green-600 hover:bg-green-50"
              }
              onClick={() => setPassResult(true)}
            >
              Pass
            </Button>
            <Button
              variant={passResult === false ? "destructive" : "outline"}
              className={
                passResult === false
                  ? "border-red-700 bg-red-600 text-white hover:bg-red-700"
                  : "border-red-600 text-red-600 hover:bg-red-50"
              }
              onClick={() => setPassResult(false)}
            >
              Fail
            </Button>
          </div>
        )}
        {manualPromptMode === "value" && (
          <div className="mt-4 flex gap-2">
            <div className="grow pb-1 text-xs">
              <p className="mb-1 text-muted-foreground">Measured Value</p>
              <Input
                type="number"
                placeholder="12.0"
                value={value}
                onChange={(e) => setValue(e.target.value)}
              />
            </div>
            <div className="grow pb-1 text-xs">
              <p className="mb-1 text-muted-foreground">Unit</p>
              <Input
                placeholder="Volt"
                value={unit}
                onChange={(e) => setUnit(e.target.value)}
              />
            </div>
          </div>
        )}
        {manualPromptMode !== "value" &&
          manualPromptRequireCommentOnFail &&
          passResult === false && (
            <div className="mt-2">
              <p className="mb-1 text-xs text-muted-foreground">
                Comment (required for Fail)
              </p>
              <Input
                placeholder="Describe failure"
                value={comment}
                onChange={(e) => setComment(e.target.value)}
              />
            </div>
          )}
        <div className="mt-4">
          <Button
            className="w-full"
            onClick={onSubmit}
            disabled={
              (manualPromptMode !== "value" && passResult === null) ||
              (manualPromptMode !== "value" &&
                passResult === false &&
                !!manualPromptRequireCommentOnFail &&
                comment.trim() === "")
            }
          >
            Submit
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default ManualTestModal;
