import Link from "next/link";
import { notFound } from "next/navigation";
import { LessonQuiz, type QuizQuestion } from "@/components/lesson-quiz";
import { getServerApiBase } from "@/lib/server-api";

interface HeadingBody {
  heading: string;
  body: string;
}

interface SyntaxPart {
  part: string;
  explanation: string;
}

interface WorkedExample {
  title: string;
  sql: string;
  output: string;
  explanation: string;
}

interface CommonMistake {
  mistake: string;
  correction: string;
  why: string;
}

interface InterviewPoint {
  question: string;
  answer: string;
}

interface LessonSource {
  title: string;
  url: string;
  date_checked: string;
}

interface LessonDetail {
  slug: string;
  level: number;
  chapter: number;
  position: number;
  title: string;
  estimated_minutes: number;
  runnable_in_playground: boolean;
  sections: {
    simple_explanation: string;
    overview: string;
    learning_objectives: string[];
    prerequisites: string[];
    detailed_theory: HeadingBody[];
    core_concepts: HeadingBody[];
    syntax: string;
    syntax_breakdown: SyntaxPart[];
    worked_examples: WorkedExample[];
    step_by_step_walkthrough: string[];
    common_mistakes: CommonMistake[];
    best_practices: string[];
    real_world_use_cases: string[];
    practice_exercises: string[];
    interview_points: InterviewPoint[];
    key_takeaways: string[];
    summary: string;
    quick_quiz: QuizQuestion[];
    further_reading: string[];
    sources: LessonSource[];
    prev_lesson_slug: string | null;
    next_lesson_slug: string | null;
  };
}

async function fetchLesson(slug: string): Promise<LessonDetail | null> {
  const apiBase = getServerApiBase();
  try {
    const res = await fetch(`${apiBase}/lessons/${slug}`, { cache: "no-store" });
    if (res.status === 404 || !res.ok) return null;
    return (await res.json()) as LessonDetail;
  } catch {
    return null;
  }
}

export default async function LessonDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const lesson = await fetchLesson(slug);
  if (!lesson) {
    notFound();
  }

  const s = lesson.sections;

  return (
    <article className="space-y-8">
      <header className="space-y-3 border-b border-border pb-6">
        <div className="flex flex-wrap items-center gap-3 text-xs font-medium uppercase tracking-wider text-accent">
          <span>Level {lesson.level}</span>
          <span>·</span>
          <span>Chapter {lesson.chapter}</span>
          <span>·</span>
          <span className="text-muted">{lesson.estimated_minutes} min</span>
          <span className="rounded border border-border bg-surface px-2 py-0.5 text-[11px] text-muted">
            MySQL 8.4
          </span>
        </div>
        <div className="flex flex-wrap items-start justify-between gap-4">
          <h1 className="text-3xl font-bold tracking-tight">{lesson.title}</h1>
          <Link
            href={`/practice?topic=${lesson.slug}`}
            className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-white transition hover:opacity-90"
          >
            Practise this topic
          </Link>
        </div>
        <div className="rounded-lg border border-border bg-surface p-4">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-primary">
            Simple Explanation
          </h2>
          <p className="mt-1.5 text-sm">{s.simple_explanation}</p>
        </div>
        <p className="max-w-3xl text-muted">{s.overview}</p>
      </header>

      <section className="grid gap-4 md:grid-cols-2">
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-primary">
            Learning Objectives
          </h2>
          <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm">
            {s.learning_objectives.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-primary">
            Prerequisites
          </h2>
          <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-muted">
            {s.prerequisites.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      </section>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold">Detailed Theory</h2>
        <div className="space-y-4">
          {s.detailed_theory.map((block) => (
            <div key={block.heading} className="rounded-lg border border-border bg-surface p-5">
              <h3 className="font-semibold">{block.heading}</h3>
              <p className="mt-2 text-sm leading-relaxed text-muted">{block.body}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold">Core Concepts</h2>
        <div className="grid gap-4 md:grid-cols-3">
          {s.core_concepts.map((concept) => (
            <div key={concept.heading} className="rounded-lg border border-border bg-surface p-5">
              <h3 className="font-semibold">{concept.heading}</h3>
              <p className="mt-2 text-sm text-muted">{concept.body}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold">Syntax Breakdown</h2>
        <pre className="overflow-x-auto rounded-lg border border-border bg-surface p-4 text-sm">
          <code>{s.syntax}</code>
        </pre>
        <div className="grid gap-2">
          {s.syntax_breakdown.map((entry) => (
            <div
              key={entry.part}
              className="flex flex-col gap-1 rounded-md border border-border bg-surface px-4 py-3 text-sm sm:flex-row sm:items-baseline sm:gap-4"
            >
              <code className="shrink-0 font-semibold text-primary">{entry.part}</code>
              <span className="text-muted">{entry.explanation}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold">
          Worked Examples ({s.worked_examples.length})
        </h2>
        {s.worked_examples.map((ex, idx) => (
          <div key={ex.title} className="rounded-lg border border-border bg-surface p-5">
            <h3 className="font-semibold">
              Example {idx + 1}: {ex.title}
            </h3>
            <pre className="mt-3 overflow-x-auto rounded-md border border-border bg-background p-3 text-sm">
              <code>{ex.sql}</code>
            </pre>
            {ex.output && (
              <div className="mt-3">
                <p className="text-xs font-semibold uppercase tracking-wider text-muted">
                  Expected Output (MySQL 8.4)
                </p>
                <pre className="mt-1 overflow-x-auto rounded-md border border-border bg-background p-3 text-xs">
                  <code>{ex.output}</code>
                </pre>
              </div>
            )}
            <p className="mt-3 text-sm text-muted">{ex.explanation}</p>
          </div>
        ))}
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold">Step-by-Step Walkthrough</h2>
        <ol className="list-decimal space-y-2 pl-5 text-sm">
          {s.step_by_step_walkthrough.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ol>
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold">Common Mistakes & Corrections</h2>
        <div className="space-y-3">
          {s.common_mistakes.map((item) => (
            <div key={item.mistake} className="rounded-lg border border-border bg-surface p-5">
              <p className="text-sm font-semibold">Mistake: {item.mistake}</p>
              <p className="mt-1.5 text-sm">
                <strong className="text-primary">Correction:</strong> {item.correction}
              </p>
              <p className="mt-1 text-sm text-muted">
                <strong>Why:</strong> {item.why}
              </p>
            </div>
          ))}
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-base font-semibold">Best Practices</h2>
          <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-muted">
            {s.best_practices.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-base font-semibold">Real-World Use Cases</h2>
          <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-muted">
            {s.real_world_use_cases.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold">Interview Points</h2>
        <div className="space-y-3">
          {s.interview_points.map((pt) => (
            <div key={pt.question} className="rounded-lg border border-border bg-surface p-5">
              <p className="font-semibold">{pt.question}</p>
              <p className="mt-2 text-sm text-muted">{pt.answer}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-lg border border-border bg-surface p-5">
        <h2 className="text-base font-semibold">Summary & Key Takeaways</h2>
        <p className="mt-2 text-sm">{s.summary}</p>
        <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-muted">
          {s.key_takeaways.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold">Quick Quiz</h2>
        <LessonQuiz questions={s.quick_quiz} />
      </section>

      <section className="rounded-lg border border-border bg-surface p-5">
        <h2 className="text-base font-semibold">Sources</h2>
        <ul className="mt-2 space-y-1.5 text-sm">
          {s.sources.map((src) => (
            <li key={src.url} className="flex flex-wrap items-baseline justify-between gap-2">
              <a
                href={src.url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-primary hover:underline"
              >
                {src.title}
              </a>
              <span className="text-xs text-muted">Checked {src.date_checked}</span>
            </li>
          ))}
        </ul>
      </section>

      <footer className="flex flex-wrap items-center justify-between gap-4 border-t border-border pt-6">
        <div className="flex items-center gap-4">
          <Link href="/lessons" className="text-sm font-medium text-muted hover:text-foreground">
            ← All Lessons
          </Link>
          {s.prev_lesson_slug && (
            <Link
              href={`/lessons/${s.prev_lesson_slug}`}
              className="rounded-md border border-border px-3 py-1.5 text-sm font-medium hover:border-primary"
            >
              ← Previous
            </Link>
          )}
        </div>
        <div className="flex items-center gap-3">
          <Link
            href={`/practice?topic=${lesson.slug}`}
            className="rounded-md border border-primary px-4 py-2 text-sm font-medium text-primary transition hover:bg-primary/10"
          >
            Practise this topic
          </Link>
          {s.next_lesson_slug && (
            <Link
              href={`/lessons/${s.next_lesson_slug}`}
              className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-white transition hover:opacity-90"
            >
              Next →
            </Link>
          )}
        </div>
      </footer>
    </article>
  );
}
