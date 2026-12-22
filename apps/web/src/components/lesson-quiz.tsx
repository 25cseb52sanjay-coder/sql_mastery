"use client";

import { useState } from "react";

export interface QuizQuestion {
  question: string;
  options: string[];
  correct_index: number;
  explanation: string;
}

export function LessonQuiz({ questions }: { questions: QuizQuestion[] }) {
  const [selected, setSelected] = useState<Record<number, number>>({});

  return (
    <div className="space-y-4">
      {questions.map((item, qIdx) => {
        const choice = selected[qIdx];
        const answered = choice !== undefined;
        const isCorrect = choice === item.correct_index;

        return (
          <div key={qIdx} className="rounded-lg border border-border bg-surface p-5">
            <p className="font-medium">{item.question}</p>
            <div className="mt-3 space-y-2">
              {item.options.map((opt, optIdx) => {
                const picked = choice === optIdx;
                return (
                  <button
                    key={optIdx}
                    type="button"
                    onClick={() => setSelected((prev) => ({ ...prev, [qIdx]: optIdx }))}
                    className={`w-full rounded-md border px-3 py-2 text-left text-sm transition ${
                      picked
                        ? optIdx === item.correct_index
                          ? "border-primary bg-primary/15 font-medium text-foreground"
                          : "border-accent bg-accent/15 font-medium text-foreground"
                        : "border-border bg-background hover:border-primary"
                    }`}
                  >
                    {opt}
                  </button>
                );
              })}
            </div>
            {answered && (
              <p className="mt-3 text-sm text-muted">
                <strong className="text-foreground">
                  {isCorrect ? "Correct." : "Not quite."}
                </strong>{" "}
                {item.explanation}
              </p>
            )}
          </div>
        );
      })}
    </div>
  );
}
