import {
  LessonsBrowser,
  type LessonSummary,
  type SyllabusLevel,
} from "@/components/lessons-browser";
import { getServerApiBase } from "@/lib/server-api";

async function fetchLessonsData(): Promise<{
  levels: SyllabusLevel[];
  lessons: LessonSummary[];
} | null> {
  const apiBase = getServerApiBase();
  try {
    const [syllabusRes, lessonsRes] = await Promise.all([
      fetch(`${apiBase}/syllabus`, { cache: "no-store" }),
      fetch(`${apiBase}/lessons`, { cache: "no-store" }),
    ]);
    if (!syllabusRes.ok || !lessonsRes.ok) return null;
    const syllabus = (await syllabusRes.json()) as { levels: SyllabusLevel[] };
    const lessons = (await lessonsRes.json()) as LessonSummary[];
    return { levels: syllabus.levels ?? [], lessons };
  } catch {
    return null;
  }
}

export default async function LessonsPage() {
  const data = await fetchLessonsData();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Theory Lessons</h1>
        <p className="mt-2 max-w-2xl text-muted">
          Structured MySQL 8.4 theory grouped by curriculum level. Only completed, verified levels
          appear here.
        </p>
      </div>

      {!data ? (
        <div className="rounded-lg border border-border bg-surface p-6">
          <h2 className="text-base font-semibold">API Not Reachable</h2>
          <p className="mt-2 text-sm text-muted">
            Start the FastAPI backend to load published lessons from{" "}
            <code className="rounded bg-background px-1.5 py-0.5 text-xs">/api/v1/lessons</code>.
          </p>
        </div>
      ) : (
        <LessonsBrowser levels={data.levels} lessons={data.lessons} />
      )}
    </div>
  );
}
