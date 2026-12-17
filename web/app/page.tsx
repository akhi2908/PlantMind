"use client";

import { Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { AttentionHome } from "@/components/AttentionHome";
import { Loading } from "@/components/ui";
import type { Role } from "@/lib/attention";
import { useApi, useSession } from "@/lib/session";
import type { CaseSummary, Kpi, PlantView, Proposal, WorkOrder } from "@/lib/types";

function Home() {
  const router = useRouter();
  const params = useSearchParams();
  const asset = params.get("asset");
  const { me } = useSession();
  const plant = useApi<PlantView>("/plant");
  const kpis = useApi<{ kpis: Kpi[] }>("/kpis?hours=72");
  const cases = useApi<{ cases: CaseSummary[] }>("/cases");
  const orders = useApi<{ work_orders: WorkOrder[] }>("/work-orders");
  const proposals = useApi<{ proposals: Proposal[] }>("/proposals?status=pending");
  if (!plant.data) return <Loading error={plant.error} />;
  const role: Role = me?.is_approver ? "approver" : "visitor";
  const parts = [kpis, cases, orders, proposals];
  const loaded = parts.every((r) => r.data != null || r.error != null);
  const errored = parts.some((r) => r.error != null);
  const select = (id: string) => {
    const next = new URLSearchParams(params.toString());
    next.set("asset", id);
    router.replace(`/?${next}`);
  };
  return (
    <AttentionHome
      role={role}
      view={plant.data}
      kpis={kpis.data?.kpis ?? []}
      cases={cases.data?.cases ?? []}
      workOrders={orders.data?.work_orders ?? []}
      proposals={proposals.data?.proposals ?? []}
      loaded={loaded}
      errored={errored}
      assetId={asset}
      onSelectAsset={select}
      onClearAsset={() => router.replace("/")}
    />
  );
}

export default function HomePage() {
  return (
    <Suspense fallback={<Loading />}>
      <Home />
    </Suspense>
  );
}
