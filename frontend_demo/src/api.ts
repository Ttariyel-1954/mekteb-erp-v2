/** Dərs 10 — Flask JSON API üçün kiçik fetch wrapper. */

export class ApiUnauthorizedError extends Error {
  constructor() {
    super("Canlı API üçün giriş lazımdır.");
    this.name = "ApiUnauthorizedError";
  }
}

interface ApiErrorBody {
  error?: string;
  message?: string;
}

export async function apiGet<T>(path: string): Promise<T> {
  const response = await fetch(path, {
    headers: { Accept: "application/json" },
    credentials: "same-origin",
  });
  const isJson = (response.headers.get("content-type") ?? "").includes("application/json");
  const payload = isJson ? ((await response.json()) as unknown) : null;

  if (response.status === 401) {
    throw new ApiUnauthorizedError();
  }
  if (!isJson) {
    throw new Error(
      "API JSON cavabı vermədi. Canlı API səhifəsini Flask ünvanı ilə açın — `pnpm dev` (5173) server API təqdim etmir.",
    );
  }
  if (!response.ok) {
    const error = (payload as ApiErrorBody | null)?.message;
    throw new Error(error ?? `API xətası: HTTP ${response.status}`);
  }
  return payload as T;
}
