// ClimatePilot shared types (mirrors backend schemas)

export interface WeatherSummary {
  condition: string;
  temperature: number;
  temperature_range: string;
  feels_like: number;
  humidity: number;
  wind_speed: number;
  wind_direction: string;
  precipitation_prob: number;
  uv_index: number;
  visibility: number;
}

export interface OutfitAdvice {
  top: string;
  bottom: string;
  outerwear: string | null;
  shoes: string;
  accessories: string[];
  carry: string[];
  reasoning: string;
}

export interface RiskItem {
  type: string;
  severity: number;
  description: string;
  time_window: string;
}

export interface RiskAlert {
  level: "low" | "medium" | "high" | "severe";
  items: RiskItem[];
}

export interface TravelAdvice {
  suitable: boolean;
  precautions: string[];
  best_times: string[];
  commute_tips: string;
}

export interface ModelInfo {
  model: string;
  total_tokens: number;
  latency_ms: number;
}

export interface AdviceResponse {
  session_id: string;
  city: string;
  weather_summary: WeatherSummary;
  outfit_advice: OutfitAdvice;
  travel_advice: TravelAdvice;
  risk_alert: RiskAlert;
  explanation: string;
  confidence: number;
  model_info: ModelInfo;
  degraded: boolean;
}

export interface UserProfile {
  user_id: string;
  gender: "male" | "female" | "other";
  city: string;
  cold_tolerance: "low" | "medium" | "high";
  dress_style: "casual" | "street" | "business" | "minimalist" | "sporty";
  commute_type: "walking" | "subway" | "driving" | "biking";
  activity: "office" | "outdoor" | "mixed" | "social";
}

export interface HistoryItem {
  session_id: string;
  date: string;
  city: string;
  weather_summary: WeatherSummary;
  outfit_advice: OutfitAdvice;
  confidence: number;
  rating: number | null;
  created_at: string;
}

export type LoadingState = "idle" | "loading" | "success" | "error";

export interface ProgressEvent {
  step: string;
  status: "running" | "done";
  label: string;
  latency_ms?: number;
  confidence?: number;
}

export interface StepProgress {
  step: string;
  status: "pending" | "running" | "done";
  label: string;
  latencyMs?: number;
  confidence?: number;
}

// Auth types
export interface AuthResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  email: string;
}

export interface UserInfo {
  user_id: string;
  email: string;
  gender: string;
  city: string;
  cold_tolerance: string;
  dress_style: string;
  commute_type: string;
  activity: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  gender?: string;
  city?: string;
  cold_tolerance?: string;
  dress_style?: string;
  commute_type?: string;
  activity?: string;
}
