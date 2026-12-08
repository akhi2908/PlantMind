"use client";
// A guided tour of the four demo moments, for visitors exploring alone. Generic: targets are found in the data.
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useSession } from "@/lib/session";
import { useChat } from "./Chat";

const STEPS = [
  {
    id: "detect",
    title: "Early fault detection",
    text: "Jump to just before a case opens and watch the alert appear, with a suggested failure mode and confidence.",
    action: "Jump to next case",
  },
  {
    id: "investigate",
    title: "Agent investigation",
    text: "Open a case and ask the agent what is wrong. It answers from trends, work orders and manuals, citing each.",
    action: "Open cases",
  },
  {
    id: "approve",
    title: "Propose and approve",
    text: "Agents propose work orders and setpoint changes with a reason and cost; approvers approve or reject them.",
    action: "Open approvals",
  },
  {
    id: "upstream",
    title: "Cross-plant reasoning",
    text: "Jump to an alert that a feeding plant explains: it is shown as upstream-caused, not as a fault here.",
    action: "Jump to upstream alert",
  },
] as const;

export function Checklist({ onClose }: { onClose: () => void }) {
  const { clockAction } = useSession();
  const { setOpen } = useChat();
  const router = useRouter();
  const [done, setDone] = useState<string[]>([]);
  useEffect(() => setDone(JSON.parse(localStorage.getItem("plantmind.tour") ?? "[]")), []);
  const mark = (id: string) => {
    const next = Array.from(new Set([...done, id]));
    setDone(next);
    localStorage.setItem("plantmind.tour", JSON.stringify(next));
  };
  const run = async (id: string) => {
    mark(id);
    if (id === "detect") {
      await clockAction({ action: "jump", target: "case", lead_minutes: 60 });
      router.push("/");
    } else if (id === "investigate") {
      router.push("/cases");
      setOpen(true);
    } else if (id === "approve") {
      router.push("/approvals");
    } else {
      await clockAction({ action: "jump", target: "upstream" });
      router.push("/alerts?kind=upstream");
    }
  };
  return (
    <div className="checklist card">
      <header>
        <strong>Guided tour</strong>
        <span className="grow" />
        <button className="ghost" onClick={onClose}>✕</button>
      </header>
      <ol>
        {STEPS.map((s) => (
          <li key={s.id} className={done.includes(s.id) ? "done" : ""}>
            <div className="step-title">{s.title}</div>
            <div className="muted small">{s.text}</div>
            <button onClick={() => run(s.id)}>{s.action}</button>
          </li>
        ))}
      </ol>
    </div>
  );
}
