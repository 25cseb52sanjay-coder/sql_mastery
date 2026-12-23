import {
  PracticeBrowser,
  type PracticeQuestion,
} from "@/components/practice-browser";
import { getServerApiBase } from "@/lib/server-api";

interface LessonOption {
  slug: string;
  title: string;
}

async function fetchPracticeData(): Promise<{
  questions: PracticeQuestion[];
  topics: LessonOption[];
} | null> {
  const apiBase = getServerApiBase();
  try {
    const [qRes, lRes] = await Promise.all([
      fetch(`${apiBase}/questions`, { cache: "no-store" }),
      fetch(`${apiBase}/lessons`, { cache: "no-store" }),
    ]);
    if (!qRes.ok || !lRes.ok) return null;
    const questions = (await qRes.json()) as PracticeQuestion[];
    const lessons = (await lRes.json()) as LessonOption[];
    return {
      questions,
      topics: lessons.map((l) => ({ slug: l.slug, title: l.title })),
    };
  } catch {
    return null;
  }
}

export default async function PracticePage({
  searchParams,
}: {
  searchParams: Promise<{ topic?: string; difficulty?: string }>;
}) {
  const sp = await searchParams;
  const data = await fetchPracticeData();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Practice</h1>
        <p className="mt-2 max-w-2xl text-muted">
          Solve MySQL 8.4 problems filtered by topic and difficulty. Solutions and explanations
          stay hidden until you click Reveal. Automated grading is not enabled yet.
        </p>
      </div>

      {!data ? (
        <div className="rounded-lg border border-border bg-surface p-6">
          <h2 className="text-base font-semibold">API Not Reachable</h2>
          <p className="mt-2 text-sm text-muted">
            Start the FastAPI backend to load published practice problems from{" "}
            <code className="rounded bg-background px-1.5 py-0.5 text-xs">/api/v1/questions</code>.
          </p>
        </div>
      ) : (
        <PracticeBrowser
          questions={data.questions}
          topics={data.topics}
          initialTopic={sp.topic ?? ""}
          initialDifficulty={sp.difficulty ?? ""}
        />
      )}
    </div>
  );
}
