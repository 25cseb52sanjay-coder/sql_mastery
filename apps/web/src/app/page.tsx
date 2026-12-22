import Link from "next/link";

export default function DashboardPage() {
  return (
    <div className="space-y-8">
      <section>
        <p className="text-sm font-medium uppercase tracking-wider text-accent">
          MySQL 8.4 Learning Platform
        </p>
        <h1 className="mt-1 text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="mt-2 max-w-2xl text-muted">
          Track your progress, resume lessons, and practice inside isolated MySQL 8.4 sandboxes.
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-sm font-medium text-muted">Completed Lessons</h2>
          <p className="mt-2 text-2xl font-bold">—</p>
          <p className="mt-1 text-xs text-muted">Sign in once auth is connected.</p>
        </div>
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-sm font-medium text-muted">Practice Accuracy</h2>
          <p className="mt-2 text-2xl font-bold">—</p>
          <p className="mt-1 text-xs text-muted">No attempts recorded yet.</p>
        </div>
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-sm font-medium text-muted">Current Streak</h2>
          <p className="mt-2 text-2xl font-bold">—</p>
          <p className="mt-1 text-xs text-muted">Starts with your first completed activity.</p>
        </div>
      </section>

      <section className="rounded-lg border border-border bg-surface p-6">
        <h2 className="text-lg font-semibold">No Activity Yet</h2>
        <p className="mt-2 max-w-2xl text-sm text-muted">
          This dashboard shows real state only — no sample numbers. Start by browsing the syllabus
          or running the backend API to load published Levels 1–4.
        </p>
        <div className="mt-4 flex flex-wrap gap-3">
          <Link
            href="/syllabus"
            className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-white transition hover:opacity-90"
          >
            View Syllabus
          </Link>
          <Link
            href="/playground"
            className="rounded-md border border-border px-4 py-2 text-sm font-medium text-foreground transition hover:border-primary"
          >
            Open Playground
          </Link>
        </div>
      </section>
    </div>
  );
}
