import { notFound } from "next/navigation";
import { NAV_ITEMS } from "@/lib/navigation";

export default async function SectionPage({
  params,
}: {
  params: Promise<{ section: string }>;
}) {
  const { section } = await params;
  const item = NAV_ITEMS.find((entry) => entry.href === `/${section}`);
  if (!item) {
    notFound();
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">{item.label}</h1>
        <p className="mt-2 max-w-2xl text-muted">{item.description}</p>
      </div>
      <div className="rounded-lg border border-border bg-surface p-6">
        <h2 className="text-base font-semibold">Not Yet Connected</h2>
        <p className="mt-2 text-sm text-muted">
          This section is part of the Phase 3 application shell. Its interactive data and backend
          endpoints are scheduled in subsequent phases — no placeholder metrics are shown here.
        </p>
      </div>
    </div>
  );
}
