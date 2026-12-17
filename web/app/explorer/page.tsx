import { redirect } from "next/navigation";

/** Nav/title say Explorer; keep /graphs as the workbench and send /explorer there. */
export default async function ExplorerRedirect({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const raw = await searchParams;
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(raw)) {
    if (typeof v === "string") q.set(k, v);
    else if (Array.isArray(v)) v.forEach((item) => q.append(k, item));
  }
  const suffix = q.toString();
  redirect(suffix ? `/graphs?${suffix}` : "/graphs");
}
