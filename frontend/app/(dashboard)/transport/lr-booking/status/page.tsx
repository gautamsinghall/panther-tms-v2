"use client";

import React, { useEffect, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { LRStatusDrawer } from "@/components/modals/lr-status-drawer";

function ShipmentStatusRedirectContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const lrId = searchParams.get("id") || searchParams.get("lr_id") || searchParams.get("status_id");

  useEffect(() => {
    if (lrId) {
      router.replace(`/transport/lr-booking?status_id=${lrId}`);
    } else {
      router.replace("/transport/lr-booking");
    }
  }, [lrId, router]);

  return (
    <LRStatusDrawer
      isOpen={true}
      lrId={lrId}
      onClose={() => router.push("/transport/lr-booking")}
    />
  );
}

export default function ShipmentStatusPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-slate-400">Loading tracking status...</div>}>
      <ShipmentStatusRedirectContent />
    </Suspense>
  );
}
