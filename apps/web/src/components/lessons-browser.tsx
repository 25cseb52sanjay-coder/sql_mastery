"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

export interface SyllabusLevel {
  id: number;
  slug: string;
  title: string;
  chapters: [number, number];
  published: boolean;
}

export interface LessonSummary {
  slug: string;
  level: number;
  chapter: number;
  position: number;
  title: string;
  estimated_minutes: number;
  runnable_in_playground: boolean;
  overview: string;
  simple_explanation: string;
}

export function LessonsBrowser({
  levels,
  lessons,
}: {
  levels: SyllabusLevel[];
  lessons: LessonSummary[];
}) {
  const [query, setQuery] = useState("");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return lessons;
    return lessons.filter(
      (item) =>
        item.title.toLowerCase().includes(q) ||
        item.overview.toLowerCase().includes(q) ||
        item.simple_explanation.toLowerCase().includes(q) ||
        `chapter ${item.chapter}`.includes(q)
    );
  }, [lessons, query]);

  const publishedLevels = levels.filter((lvl) => lvl.published);

  if (publishedLevels.length === 0 || lessons.length === 0) {
    return (
      <div className="rounded-lg border border-border bg-surface p-6">
        <h2 className="text-base font-semibold">No Published Levels Yet</h2>
        <p className="mt-2 text-sm text-muted">
          Completed levels will appear here once their MySQL 8.4 outputs have been verified and
          published.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <label htmlFor="lesson-search" className="sr-only">
          Search lessons
        </label>
        <input
          id="lesson-search"
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search topics by title or concept…"
          className="w-full max-w-md rounded-md border border-border bg-surface px-3 py-2 text-sm outline-none focus:border-primary"
        />
      </div>

      {filtered.length === 0 ? (
        <div className="rounded-lg border border-border bg-surface p-6">
          <p className="text-sm text-muted">No lessons match “{query}”.</p>
        </div>
      ) : (
        <div className="space-y-8">
          {publishedLevels.map((level) => {
            const group = filtered.filter((item) => item.level === level.id);
            if (group.length === 0) return null;
            return (
              <section key={level.id} className="space-y-3">
                <div className="border-b border-border pb-2">
                  <p className="text-xs font-medium uppercase tracking-wider text-accent">
                    Level {level.id}
                  </p>
                  <h2 className="text-xl font-semibold">{level.title}</h2>
                </div>
                <div className="grid gap-4">
                  {group.map((lesson) => (
                    <Link
                      key={lesson.slug}
                      href={`/lessons/${lesson.slug}`}
                      className="block rounded-lg border border-border bg-surface p-5 transition hover:border-primary"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <p className="text-xs font-medium uppercase tracking-wider text-accent">
                          Chapter {lesson.chapter}
                        </p>
                        <span className="text-xs text-muted">{lesson.estimated_minutes} min</span>
                      </div>
                      <h3 className="mt-1 text-lg font-semibold">{lesson.title}</h3>
                      <p className="mt-1 text-sm text-muted">
                        {lesson.simple_explanation || lesson.overview}
                      </p>
                    </Link>
                  ))}
                </div>
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
