import Link from "next/link";

export default function NotFound() {
  return (
    <div className="card">
      <h2>Page not found</h2>
      <p className="muted">There is nothing here. <Link href="/">Back to the plant</Link></p>
    </div>
  );
}
