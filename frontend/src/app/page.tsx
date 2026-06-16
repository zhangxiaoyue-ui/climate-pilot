"use client";

import { useState, useCallback, useEffect } from "react";
import { useGeolocation } from "@/hooks/useGeolocation";
import { useAdvice } from "@/hooks/useAdvice";
import { useUserProfile } from "@/hooks/useUserProfile";
import WeatherSummary from "@/components/WeatherSummary";
import OutfitAdvice from "@/components/OutfitAdvice";
import RiskAlert from "@/components/RiskAlert";
import TravelAdvice from "@/components/TravelAdvice";
import LoadingState from "@/components/LoadingState";
import ErrorState from "@/components/ErrorState";
import ConfidenceBadge from "@/components/ConfidenceBadge";
import FeedbackWidget from "@/components/FeedbackWidget";
import LocationDetector from "@/components/LocationDetector";
import DateSelector from "@/components/DateSelector";

export default function Home() {
  const geo = useGeolocation();
  const advice = useAdvice();
  const { profile, userId } = useUserProfile();
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10));
  const [city, setCity] = useState("");

  // Auto-detect city: let backend determine from coordinates
  const handleGetAdvice = useCallback(async () => {
    if (!geo.lat || !geo.lng) return;
    setCity("");  // Let backend auto-detect
    await advice.getAdvice({
      user_id: userId,
      lat: geo.lat,
      lng: geo.lng,
      date,
      city: city || "",  // Empty = backend auto-detect
    });
  }, [geo.lat, geo.lng, city, userId, date, advice]);

  // Auto-fetch on first load when geolocation ready
  useEffect(() => {
    if (geo.lat && geo.lng && userId && advice.state === "idle") {
      handleGetAdvice();
    }
  }, [geo.lat, geo.lng, userId, advice.state, handleGetAdvice]);

  return (
    <div className="space-y-4">
      {/* Header section */}
      <div className="flex items-center justify-between">
        <LocationDetector
          city={advice.data?.city || city || geo.city || "定位中..."}
          loading={geo.loading}
          error={geo.error}
          onRetry={geo.detect}
        />
        <DateSelector date={date} onChange={setDate} />
      </div>

      {/* CTA Button */}
      {advice.state === "idle" && !advice.data && (
        <div className="text-center py-8">
          <p className="text-gray-500 mb-4 text-lg">今天应该怎么穿?</p>
          <button
            onClick={handleGetAdvice}
            disabled={geo.loading}
            className="btn-primary text-lg px-10 py-4"
          >
            {geo.loading ? "定位中..." : "获取穿搭建议"}
          </button>
          <p className="text-xs text-gray-400 mt-2">AI 将分析天气 + 你的偏好，给出建议</p>
        </div>
      )}

      {/* Loading */}
      {advice.state === "loading" && <LoadingState steps={advice.steps} />}

      {/* Error */}
      {advice.state === "error" && (
        <ErrorState message={advice.error || "未知错误"} onRetry={handleGetAdvice} />
      )}

      {/* Results */}
      {advice.data && (
        <>
          <WeatherSummary data={advice.data.weather_summary} />
          <RiskAlert data={advice.data.risk_alert} />
          <OutfitAdvice data={advice.data.outfit_advice} />
          <TravelAdvice data={advice.data.travel_advice} />

          {/* Explanation & Confidence */}
          <div className="card">
            <p className="text-sm text-gray-600 leading-relaxed">
              {advice.data.explanation}
            </p>
            <div className="mt-3 flex items-center justify-between">
              <ConfidenceBadge
                confidence={advice.data.confidence}
                degraded={advice.data.degraded}
              />
              <span className="text-xs text-gray-400">
                {advice.data.model_info.latency_ms}ms
              </span>
            </div>
          </div>

          {/* Feedback */}
          <FeedbackWidget sessionId={advice.data.session_id} />

          {/* Refresh button */}
          <div className="text-center pb-8">
            <button
              onClick={handleGetAdvice}
              className="text-sm text-primary-600 hover:underline"
            >
              刷新建议
            </button>
          </div>
        </>
      )}
    </div>
  );
}
