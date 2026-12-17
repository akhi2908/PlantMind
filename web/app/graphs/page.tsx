"use client";

import { Suspense } from "react";
import { GraphsWorkbench } from "@/components/GraphsWorkbench";
import { Loading } from "@/components/ui";

export default function GraphsPage() {
  return (
    <Suspense fallback={<Loading />}>
      <GraphsWorkbench />
    </Suspense>
  );
}
