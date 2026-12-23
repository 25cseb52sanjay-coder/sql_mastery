import { getServerApiBase } from "@/lib/server-api";

interface SyllabusLevel {
  id: number;
  slug: string;
  title: string;
  chapters: [number, number];
  published: boolean;
}

interface SyllabusData {
  version: string;
  target_initial_release_levels: number[];
  levels: SyllabusLevel[];
}

async function fetchSyllabus(): Promise<SyllabusData | null> {
  const apiBase = getServerApiBase();
  try {
    const res = await fetch(`${apiBase}/syllabus`, { cache: "no-store" });
    if (!res.ok) return null;
    return (await res.json()) as SyllabusData;
  } catch {
    return null;
  }
}

export default async function SyllabusPage() {
  const syllabus = await fetchSyllabus();
  const publishedLevels = syllabus?.levels.filter((level) => level.published) ?? [];
  const plannedCount = syllabus ? syllabus.levels.length - publishedLevels.length : 0;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Syllabus</h1>
        <p className="mt-2 max-w-2xl text-muted">
          Structured progression across MySQL 8.4 foundations, DDL, DML, DQL, intermediate queries,
          performance, database design, and production operations.
        </p>
      </div>

      {!syllabus ? (
        <div className="rounded-lg border border-border bg-surface p-6">
          <h2 className="text-base font-semibold">API Not Reachable</h2>
          <p className="mt-2 text-sm text-muted">
            Start the FastAPI backend to load syllabus metadata from{" "}
            <code className="rounded bg-background px-1.5 py-0.5 text-xs">
              /api/v1/syllabus
            </code>
            .
          </p>
        </div>
      ) : publishedLevels.length === 0 ? (
        <div className="rounded-lg border border-border bg-surface p-6">
          <h2 className="text-base font-semibold">No Published Chapters Yet</h2>
          <p className="mt-2 text-sm text-muted">
            Syllabus v{syllabus.version} defines {syllabus.levels.length} levels (
            {plannedCount} currently unpublished). Unfinished chapters remain hidden until authored
            and validated in Phase 4 and Phase 7.
          </p>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2">
          {publishedLevels.map((level) => (
            <article key={level.id} className="rounded-lg border border-border bg-surface p-5">
              <p className="text-xs font-medium uppercase tracking-wider text-accent">
                Level {level.id}
              </p>
              <h2 className="mt-1 text-lg font-semibold">{level.title}</h2>
              <p className="mt-1 text-sm text-muted">
                Chapters {level.chapters[0]}–{level.chapters[1]}
              </p>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
