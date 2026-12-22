import Link from "next/link";
import { notFound } from "next/navigation";
import { LessonQuiz, type QuizQuestion } from "@/components/lesson-quiz";

interface CoreConcept {
  heading: string;
  body: string;
}

interface WorkedExample {
  title: string;
  sql: string;
  output: string;
  explanation: string;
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
    overview: string;
    learning_objectives: string[];
    prerequisites: string[];
    core_concepts: CoreConcept[];
    syntax: string;
    worked_examples: WorkedExample[];
    step_by_step_walkthrough: string[];
    common_mistakes: string[];
    best_practices: string[];
    real_world_use_cases: string[];
    practice_exercises: string[];
    key_takeaways: string[];
    quick_quiz: QuizQuestion[];
    further_reading: string[];
    next_lesson_slug: string | null;
  };
}

async function fetchLesson(slug: string): Promise<LessonDetail | null> {
  const apiBase = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";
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
      <header className="space-y-2 border-b border-border pb-6">
        <div className="flex flex-wrap items-center gap-3 text-xs font-medium uppercase tracking-wider text-accent">
          <span>Level {lesson.level}</span>
          <span>·</span>
          <span>Chapter {lesson.chapter}</span>
          <span>·</span>
          <span className="text-muted">{lesson.estimated_minutes} min</span>
          {!lesson.runnable_in_playground && (
            <span className="rounded border border-border bg-surface px-2 py-0.5 text-[11px] text-muted">
              Conceptual Lesson
            </span>
          )}
        </div>
        <h1 className="text-3xl font-bold tracking-tight">{lesson.title}</h1>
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
        <h2 className="text-xl font-semibold">Syntax</h2>
        <pre className="overflow-x-auto rounded-lg border border-border bg-surface p-4 text-sm">
          <code>{s.syntax}</code>
        </pre>
      </section>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold">Worked Examples</h2>
        {s.worked_examples.map((ex) => (
          <div key={ex.title} className="rounded-lg border border-border bg-surface p-5">
            <h3 className="font-semibold">{ex.title}</h3>
            <pre className="mt-3 overflow-x-auto rounded-md border border-border bg-background p-3 text-sm">
              <code>{ex.sql}</code>
            </pre>
            <p className="mt-3 text-sm">
              <strong>Output:</strong> <span className="text-muted">{ex.output}</span>
            </p>
            <p className="mt-1 text-sm text-muted">{ex.explanation}</p>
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

      <section className="grid gap-4 md:grid-cols-2">
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-base font-semibold">Common Mistakes</h2>
          <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-muted">
            {s.common_mistakes.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-base font-semibold">Best Practices</h2>
          <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-muted">
            {s.best_practices.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-base font-semibold">Real-World Use Cases</h2>
          <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-muted">
            {s.real_world_use_cases.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="text-base font-semibold">Practice Exercises</h2>
          <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-muted">
            {s.practice_exercises.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      </section>

      <section className="rounded-lg border border-border bg-surface p-5">
        <h2 className="text-base font-semibold">Key Takeaways</h2>
        <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm">
          {s.key_takeaways.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold">Quick Quiz</h2>
        <LessonQuiz questions={s.quick_quiz} />
      </section>

      <footer className="flex flex-wrap items-center justify-between gap-4 border-t border-border pt-6">
        <Link href="/lessons" className="text-sm font-medium text-muted hover:text-foreground">
          ← All Lessons
        </Link>
        {s.next_lesson_slug && (
          <Link
            href={`/lessons/${s.next_lesson_slug}`}
            className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-white transition hover:opacity-90"
          >
            Next Lesson →
          </Link>
        )}
      </footer>
    </article>
  );
}
