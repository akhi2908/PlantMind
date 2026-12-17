"use client";
// Plant time. Sessions always follow the latest data; history is browsed through the trend windows instead.
import { useSession, useDisplayTime } from "@/lib/session";
import { fmtDuration, fmtTime } from "@/lib/format";

const STALE_S = 5 * 60;

export function ClockBar() {
  const { clock } = useSession();
  const shown = useDisplayTime();
  if (!clock || !shown) return <div className="clockbar muted">Connecting to the plant…</div>;
  const lag = (Date.now() - Date.parse(clock.live_time)) / 1000;
  return (
    <div className="clockbar">
      <div className="clock-time">
        <span className="mode mode-live">LIVE</span>
        <span className="time" title="Plant time (latest data)">{fmtTime(shown, true)}</span>
        {lag > STALE_S && (
          <span className="behind" title="Latest plant data compared with real time">
            data {fmtDuration(lag)} behind real time
          </span>
        )}
      </div>
    </div>
  );
}
