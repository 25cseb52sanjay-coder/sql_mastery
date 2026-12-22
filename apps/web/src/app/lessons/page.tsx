import Link from "next/link";

interface LessonSummary {
  slug: string;
  level: number;
  chapter: number;
  position: number;
  title: string;
  estimated_minutes: number;
  runnable_in_playground: boolean;
  overview: string;
}

async function fetchLessons(): Promise<LessonSummary[] | null> {
  const apiBase = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";
  try {
    const res = await fetch(`${apiBase}/lessons`, { cache: "no-store" });
    if (!res.ok) return null;
    return (await res.json()) as LessonSummary[];
  } catch {
    return null;
  }
}

export default async function LessonsPage() {
  const lessons = await fetchLessons();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Lessons</h1>
        <p className="mt-2 max-w-2xl text-muted">
          Structured 15-part lessons validated in CI and served from Git-managed content.
        </p>
      </div>

      {!lessons ? (
        <div className="rounded-lg border border-border bg-surface p-6">
          <h2 className="text-base font-semibold">API Not Reachable</h2>
          <p className="mt-2 text-sm text-muted">
            Start the FastAPI backend to load lessons from{" "}
            <code className="rounded bg-background px-1.5 py-0.5 text-xs">/api/v1/lessons</code>.
          </p>
        </div>
      ) : lessons.length === 0 ? (
        <div className="rounded-lg border border-border bg-surface p-6">
          <h2 className="text-base font-semibold">No Published Lessons Yet</h2>
          <p className="mt-2 text-sm text-muted">
            Unfinished lessons remain hidden until authored and validated.
          </p>
        </div>
      ) : (
        <div className="grid gap-4">
          {lessons.map((lesson) => (
            <Link
              key={lesson.slug}
              href={`/lessons/${lesson.slug}`}
              className="block rounded-lg border border-border bg-surface p-5 transition hover:border-primary"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-xs font-medium uppercase tracking-wider text-accent">
                  Level {lesson.level} · Chapter {lesson.chapter}
                </p>
                <span className="text-xs text-muted">{lesson.estimated_minutes} min</span>
              </div>
              <h2 className="mt-1 text-lg font-semibold">{lesson.title}</h2>
              <p className="mt-1 text-sm text-muted">{lesson.overview}</p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
