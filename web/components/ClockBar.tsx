"use client";
// The time machine. Live by default; rewinding, playing, changing speed or jumping switches to replay.
import { useSession, useDisplayTime } from "@/lib/session";
import { fmtDuration, fmtTime } from "@/lib/format";
import { useState } from "react";

const SPEEDS = [1, 60, 600, 3600, 21600];
const HOUR = 3600_000;

export function ClockBar() {
  const { clock, clockAction } = useSession();
  const shown = useDisplayTime();
  const [scrub, setScrub] = useState<number | null>(null);
  const [note, setNote] = useState<string | null>(null);
  if (!clock || !shown) return <div className="clockbar muted">Starting your session…</div>;
  const start = Date.parse(clock.sim_start);
  const end = Date.parse(clock.sim_end);
  const now = shown.getTime();
  const live = clock.mode === "live";
  const behind = (Date.parse(clock.live_time) - now) / 1000; // negative: ahead (batch data runs past today)
  const seek = (t: number) => clockAction({ action: "seek", time: new Date(Math.max(start, Math.min(end, t))).toISOString() });
  const jump = async (target: string, lead = 0) => {
    const st = await clockAction({ action: "jump", target, lead_minutes: lead });
    setNote(st && !st.jumped ? "Nothing more of that kind in the data" : null);
    if (st && !st.jumped) setTimeout(() => setNote(null), 4000);
  };
  return (
    <div className="clockbar">
      <div className="clock-time">
        <span className={`mode mode-${clock.mode}`}>{live ? "LIVE" : "REPLAY"}</span>
        <span className="time" title="Plant time of your session">{fmtTime(shown, true)}</span>
        {!live && behind > 60 && <span className="behind">{fmtDuration(behind)} behind live</span>}
        {!live && behind < -60 && <span className="behind">{fmtDuration(behind)} ahead of live</span>}
        {!live && Math.abs(behind) <= 60 && <span className="behind">at live time</span>}
      </div>
      <div className="clock-controls">
        <button title="Back one day" onClick={() => seek(now - 24 * HOUR)}>−1 d</button>
        <button title="Back one hour" onClick={() => seek(now - HOUR)}>−1 h</button>
        {!live && clock.playing ? (
          <button onClick={() => clockAction({ action: "pause" })} title="Pause">❚❚</button>
        ) : (
          <button onClick={() => clockAction({ action: "play" })} title="Play (replay)">▶</button>
        )}
        <button title="Forward one hour" onClick={() => seek(now + HOUR)}>+1 h</button>
        <select
          value={live ? "" : String(clock.speed)}
          onChange={(e) => clockAction({ action: "speed", speed: Number(e.target.value) })}
          title="Replay speed"
        >
          {live && <option value="">speed</option>}
          {SPEEDS.map((s) => (
            <option key={s} value={s}>
              {s === 1 ? "1× (real time)" : `${s}×`}
            </option>
          ))}
        </select>
        <span className="sep" />
        <button onClick={() => jump("alert")} title="Jump to the next alert of any kind">Next alert</button>
        <button onClick={() => jump("fault", 60)} title="Jump to an hour before the next unexplained fault alert, and play">
          Next fault
        </button>
        <button onClick={() => jump("case", 60)} title="Jump to an hour before the next case opens, and play">
          Next case
        </button>
        <span className="sep" />
        <button className={live ? "primary" : ""} disabled={live} onClick={() => clockAction({ action: "live" })}>
          Back to live
        </button>
      </div>
      <input
        className="scrubber"
        type="range"
        min={start}
        max={end}
        step={10 * 60 * 1000}
        value={scrub ?? now}
        onChange={(e) => setScrub(Number(e.target.value))}
        onMouseUp={() => scrub !== null && seek(scrub).finally(() => setScrub(null))}
        onTouchEnd={() => scrub !== null && seek(scrub).finally(() => setScrub(null))}
        onKeyUp={() => scrub !== null && seek(scrub).finally(() => setScrub(null))}
        title={scrub ? fmtTime(new Date(scrub)) : "Drag to move through the data"}
      />
      {note && <div className="clock-note">{note}</div>}
    </div>
  );
}
