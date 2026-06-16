import type { AdviceResponse, UserProfile, ProgressEvent, AuthResponse, UserInfo } from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

// ── Token management ─────────────────────────────────────────────

const TOKEN_KEY = "climatepilot_token";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

function authHeaders(): Record<string, string> {
  const token = getToken();
  if (!token) return { "Content-Type": "application/json" };
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  };
}

export async function fetchAdvice(params: {
  user_id: string;
  lat: number;
  lng: number;
  date: string;
  city: string;
}): Promise<AdviceResponse> {
  const res = await fetch(`${BASE_URL}/advice`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export async function fetchAdviceStream(
  params: {
    user_id: string;
    lat: number;
    lng: number;
    date: string;
    city: string;
  },
  callbacks: {
    onProgress: (event: ProgressEvent) => void;
    onResult: (data: AdviceResponse) => void;
    onError: (message: string) => void;
  }
): Promise<void> {
  let res: Response;
  try {
    res = await fetch(`${BASE_URL}/advice/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(params),
    });
  } catch {
    callbacks.onError("无法连接到服务器");
    return;
  }

  if (!res.ok) {
    callbacks.onError(`服务器错误: ${res.status}`);
    return;
  }

  const reader = res.body?.getReader();
  if (!reader) {
    callbacks.onError("浏览器不支持流式响应");
    return;
  }

  const decoder = new TextDecoder();
  let buffer = "";

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() || "";

      let eventType = "";
      for (const line of lines) {
        if (line.startsWith("event: ")) {
          eventType = line.slice(7).trim();
        } else if (line.startsWith("data: ")) {
          const dataStr = line.slice(6).trim();
          if (eventType === "progress" && dataStr) {
            callbacks.onProgress(JSON.parse(dataStr));
          } else if (eventType === "result" && dataStr) {
            callbacks.onResult(JSON.parse(dataStr));
          }
          eventType = "";
        }
      }
    }
  } catch (err: any) {
    callbacks.onError(err.message || "流式传输中断");
  }
}

export async function fetchUserProfile(userId: string): Promise<UserProfile | null> {
  try {
    const res = await fetch(`${BASE_URL}/user/profile?user_id=${userId}`);
    if (res.status === 404) return null;
    if (!res.ok) throw new Error(`API error: ${res.status}`);
    const data = await res.json();
    return data.profile;
  } catch {
    return null;
  }
}

export async function saveUserProfile(profile: UserProfile): Promise<void> {
  const res = await fetch(`${BASE_URL}/user/profile`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(profile),
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
}

export async function submitFeedback(sessionId: string, rating: number, comment = ""): Promise<void> {
  await fetch(`${BASE_URL}/feedback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, rating, comment }),
  });
}

// ── Auth API ──────────────────────────────────────────────────────

export async function register(req: {
  email: string;
  password: string;
  gender?: string;
  city?: string;
  cold_tolerance?: string;
  dress_style?: string;
  commute_type?: string;
  activity?: string;
}): Promise<AuthResponse> {
  const res = await fetch(`${BASE_URL}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: `注册失败 (${res.status})` }));
    throw new Error(err.detail || "注册失败");
  }
  const data: AuthResponse = await res.json();
  setToken(data.access_token);
  return data;
}

export async function login(email: string, password: string): Promise<AuthResponse> {
  const res = await fetch(`${BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: `登录失败 (${res.status})` }));
    throw new Error(err.detail || "登录失败");
  }
  const data: AuthResponse = await res.json();
  setToken(data.access_token);
  return data;
}

export async function fetchMe(): Promise<UserInfo | null> {
  const token = getToken();
  if (!token) return null;
  const res = await fetch(`${BASE_URL}/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) {
    clearToken();
    return null;
  }
  return res.json();
}

export function logout(): void {
  clearToken();
  if (typeof window !== "undefined") {
    window.location.href = "/";
  }
}
