"use client";
// Deep links to /cases/<id> land on the Cases selection pane with that id selected.
import { useRouter } from "next/navigation";
import { use, useEffect } from "react";
import { enc } from "@/lib/format";
import { ModeNav } from "@/components/ModeNav";
import { Loading } from "@/components/ui";
import { WORK_LINKS } from "@/lib/modes";

export default function CaseRedirect({ params }: { params: Promise<{ id: string }> }) {
  const id = decodeURIComponent(use(params).id);
  const router = useRouter();
  useEffect(() => {
    router.replace(`/cases?id=${enc(id)}`);
  }, [id, router]);
  return (
    <>
      <ModeNav links={WORK_LINKS} label="Work" />
      <Loading />
    </>
  );
}
