// Base API client for backend services. Wire to the decision/investigation APIs.
const BASE_URL = import.meta.env.VITE_API_BASE ?? '/api';

export async function apiGet<T>(path: string): Promise<T> {
  const resp = await fetch(`${BASE_URL}${path}`);
  if (!resp.ok) throw new Error(`API ${resp.status}`);
  return resp.json() as Promise<T>;
}

export async function apiPost<T>(
  path: string,
  body?: unknown,
): Promise<T> {
  const resp = await fetch(`${BASE_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await resp.json().catch(() => null);
  if (!resp.ok) {
    const error = new Error(`API ${resp.status}`) as Error & { status?: number };
    error.status = resp.status;
    throw error;
  }
  return data as T;
}

// ---------------------------------------------------------------- analyst ---
// Choose one source at build time. A failed live request must stay visible.
const ANALYST_API_BASE = import.meta.env.VITE_ANALYST_API_BASE?.replace(/\/$/, '') || '/api';

const ANALYST_JSON_HEADERS = { 'Content-Type': 'application/json' };

async function analystRequest<T>(
  url: string,
  method: 'GET' | 'POST',
  body?: unknown,
): Promise<T> {
  const resp = await fetch(url, {
    method,
    headers: ANALYST_JSON_HEADERS,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await resp.json();
  if (!resp.ok) {
    const error = new Error(`API ${resp.status}`) as Error & { status?: number };
    error.status = resp.status;
    throw error;
  }
  return data as T;
}

async function analystFetch<T>(
  path: string,
  method: 'GET' | 'POST',
  body?: unknown,
): Promise<T> {
  return analystRequest<T>(`${ANALYST_API_BASE}${path}`, method, body);
}

export function analystGet<T>(path: string): Promise<T> {
  return analystFetch<T>(path, 'GET');
}

export function analystPost<T>(path: string, body?: unknown): Promise<T> {
  return analystFetch<T>(path, 'POST', body);
}