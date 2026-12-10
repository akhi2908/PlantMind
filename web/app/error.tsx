"use client";
// Shown when a page throws: a short message and a retry, never a stack trace.
export default function Error({ reset }: { error: Error; reset: () => void }) {
  return (
    <div className="card">
      <h2>Something went wrong</h2>
      <p className="muted">This page could not be shown. The plant keeps running; try again in a moment.</p>
      <button className="primary" onClick={reset}>Try again</button>
    </div>
  );
}
