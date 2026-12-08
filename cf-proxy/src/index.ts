export interface Env {
  MODAL_ORIGIN: string;
  API_KEY: string;
  MODAL_KEY: string;
  MODAL_SECRET: string;
}

function timingSafeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) {
    diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  }
  return diff === 0;
}

function checkBearer(request: Request, expected: string | undefined): boolean {
  if (!expected) return false;
  const auth = request.headers.get("authorization");
  if (!auth || !auth.startsWith("Bearer ")) return false;
  return timingSafeEqual(auth.slice(7).trim(), expected);
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    if (!checkBearer(request, env.API_KEY)) {
      return new Response(
        JSON.stringify({ error: { message: "Unauthorized", type: "invalid_request_error" } }),
        { status: 401, headers: { "content-type": "application/json; charset=utf-8" } }
      );
    }

    const url = new URL(request.url);
    const upstreamUrl = new URL(url.pathname + url.search, env.MODAL_ORIGIN);
    const headers = new Headers(request.headers);
    headers.delete("authorization");
    headers.set("Modal-Key", env.MODAL_KEY);
    headers.set("Modal-Secret", env.MODAL_SECRET);
    headers.delete("host");

    return fetch(upstreamUrl.toString(), {
      method: request.method,
      headers,
      body: request.method === "GET" || request.method === "HEAD" ? undefined : request.body,
    });
  },
};
