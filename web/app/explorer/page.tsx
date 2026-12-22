import { redirect } from "next/navigation";

/** Keep /explorer as an alias of the Explore workbench at /graphs. */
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
