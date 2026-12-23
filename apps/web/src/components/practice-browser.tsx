"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { apiFetch } from "@/lib/api";

export interface PracticeQuestion {
  id: string;
  level: number;
  chapter_id: number;
  topic_slug: string;
  type: string;
  difficulty: "easy" | "medium" | "hard";
  prompt: string;
  dataset_id: string | null;
  tables_used: string[];
  sample_data: string | null;
  expected_result: string;
  hint_count: number;
}

interface RevealedSolution {
  solution: string;
  explanation: string;
}

export function PracticeBrowser({
  questions,
  topics,
  initialTopic,
  initialDifficulty,
}: {
  questions: PracticeQuestion[];
  topics: { slug: string; title: string }[];
  initialTopic: string;
  initialDifficulty: string;
}) {
  const router = useRouter();
  const [topic, setTopic] = useState(initialTopic);
  const [difficulty, setDifficulty] = useState(initialDifficulty);
  const [hints, setHints] = useState<Record<string, string[]>>({});
  const [solutions, setSolutions] = useState<Record<string, RevealedSolution>>({});
  const [loadingId, setLoadingId] = useState<string | null>(null);
  const [errorId, setErrorId] = useState<Record<string, string>>({});

  function updateFilters(nextTopic: string, nextDifficulty: string) {
    setTopic(nextTopic);
    setDifficulty(nextDifficulty);
    const params = new URLSearchParams();
    if (nextTopic) params.set("topic", nextTopic);
    if (nextDifficulty) params.set("difficulty", nextDifficulty);
    const qs = params.toString();
    router.replace(qs ? `/practice?${qs}` : "/practice");
  }

  async function handleLoadHints(id: string) {
    setLoadingId(`hints-${id}`);
    setErrorId((prev) => ({ ...prev, [id]: "" }));
    try {
      const data = await apiFetch<{ id: string; hints: string[] }>(`/questions/${id}/hints`);
      setHints((prev) => ({ ...prev, [id]: data.hints }));
    } catch {
      setErrorId((prev) => ({ ...prev, [id]: "Unable to load hints." }));
    } finally {
      setLoadingId(null);
    }
  }

  async function handleReveal(id: string) {
    setLoadingId(`reveal-${id}`);
    setErrorId((prev) => ({ ...prev, [id]: "" }));
    try {
      const data = await apiFetch<RevealedSolution>(`/questions/${id}/reveal`, {
        method: "POST",
      });
      setSolutions((prev) => ({ ...prev, [id]: data }));
    } catch {
      setErrorId((prev) => ({ ...prev, [id]: "Unable to reveal solution." }));
    } finally {
      setLoadingId(null);
    }
  }

  const filtered = questions.filter((q) => {
    if (topic && q.topic_slug !== topic) return false;
    if (difficulty && q.difficulty !== difficulty) return false;
    return true;
  });

  if (questions.length === 0) {
    return (
      <div className="rounded-lg border border-border bg-surface p-6">
        <h2 className="text-base font-semibold">No Published Practice Problems Yet</h2>
        <p className="mt-2 text-sm text-muted">
          Practice problems appear here once their outputs have been verified on MySQL 8.4 and the
          level is published.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap gap-3">
        <div>
          <label htmlFor="topic-filter" className="block text-xs font-medium text-muted">
            Topic
          </label>
          <select
            id="topic-filter"
            value={topic}
            onChange={(e) => updateFilters(e.target.value, difficulty)}
            className="mt-1 rounded-md border border-border bg-surface px-3 py-2 text-sm outline-none focus:border-primary"
          >
            <option value="">All topics</option>
            {topics.map((t) => (
              <option key={t.slug} value={t.slug}>
                {t.title}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="difficulty-filter" className="block text-xs font-medium text-muted">
            Difficulty
          </label>
          <select
            id="difficulty-filter"
            value={difficulty}
            onChange={(e) => updateFilters(topic, e.target.value)}
            className="mt-1 rounded-md border border-border bg-surface px-3 py-2 text-sm outline-none focus:border-primary"
          >
            <option value="">All difficulties</option>
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
        </div>
      </div>

      {filtered.length === 0 ? (
        <div className="rounded-lg border border-border bg-surface p-6">
          <p className="text-sm text-muted">No problems match the selected filters.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {filtered.map((q) => {
            const qHints = hints[q.id];
            const revealed = solutions[q.id];
            const err = errorId[q.id];

            return (
              <article key={q.id} className="space-y-3 rounded-lg border border-border bg-surface p-5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="text-xs font-medium uppercase tracking-wider text-accent">
                    Chapter {q.chapter_id} · {q.topic_slug} · {q.type}
                  </p>
                  <span className="rounded border border-border bg-background px-2 py-0.5 text-xs capitalize text-muted">
                    {q.difficulty}
                  </span>
                </div>

                <p className="text-sm font-medium leading-relaxed">{q.prompt}</p>

                {(q.dataset_id || q.tables_used.length > 0 || q.sample_data) && (
                  <div className="rounded-md border border-border bg-background p-3 text-xs text-muted">
                    {q.dataset_id && (
                      <p>
                        <strong className="text-foreground">Dataset:</strong> {q.dataset_id}
                      </p>
                    )}
                    {q.tables_used.length > 0 && (
                      <p className="mt-1">
                        <strong className="text-foreground">Tables:</strong>{" "}
                        {q.tables_used.join(", ")}
                      </p>
                    )}
                    {q.sample_data && (
                      <pre className="mt-2 overflow-x-auto whitespace-pre-wrap">
                        <code>{q.sample_data}</code>
                      </pre>
                    )}
                  </div>
                )}

                {q.expected_result && (
                  <div className="rounded-md border border-border bg-background p-3">
                    <p className="text-xs font-semibold uppercase tracking-wider text-muted">
                      Expected Result
                    </p>
                    <pre className="mt-1 overflow-x-auto whitespace-pre-wrap text-xs">
                      <code>{q.expected_result}</code>
                    </pre>
                  </div>
                )}

                <div className="flex flex-wrap gap-2">
                  {q.hint_count > 0 && !qHints && (
                    <button
                      type="button"
                      disabled={loadingId === `hints-${q.id}`}
                      onClick={() => handleLoadHints(q.id)}
                      className="rounded-md border border-border px-3 py-1.5 text-xs font-medium hover:border-primary disabled:opacity-60"
                    >
                      {loadingId === `hints-${q.id}` ? "Loading…" : `Show Hints (${q.hint_count})`}
                    </button>
                  )}
                  {!revealed && (
                    <button
                      type="button"
                      disabled={loadingId === `reveal-${q.id}`}
                      onClick={() => handleReveal(q.id)}
                      className="rounded-md bg-primary px-3 py-1.5 text-xs font-medium text-white hover:opacity-90 disabled:opacity-60"
                    >
                      {loadingId === `reveal-${q.id}` ? "Revealing…" : "Reveal Solution"}
                    </button>
                  )}
                </div>

                {err && <p className="text-xs text-accent">{err}</p>}

                {qHints && (
                  <div className="rounded-md border border-border bg-background p-3 text-xs">
                    <p className="font-semibold">Hints</p>
                    <ul className="mt-1 list-disc space-y-1 pl-4 text-muted">
                      {qHints.map((h) => (
                        <li key={h}>{h}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {revealed && (
                  <div className="rounded-md border border-primary/40 bg-background p-3 text-xs">
                    <p className="font-semibold text-primary">Solution</p>
                    <pre className="mt-1 overflow-x-auto whitespace-pre-wrap text-xs">
                      <code>{revealed.solution}</code>
                    </pre>
                    <p className="mt-2 text-muted">
                      <strong className="text-foreground">Explanation:</strong>{" "}
                      {revealed.explanation}
                    </p>
                  </div>
                )}
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
