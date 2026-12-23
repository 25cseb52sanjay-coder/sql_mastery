/**
 * Server-only helper returning the absolute backend API base URL.
 * Uses API_ORIGIN (without trailing slash) so Server Components never rely on
 * relative browser paths.
 */
export function getServerApiBase(): string {
  const origin = (process.env.API_ORIGIN ?? "http://127.0.0.1:8000").replace(/\/+$/, "");
  return `${origin}/api/v1`;
}
