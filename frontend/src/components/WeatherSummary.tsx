"use client";

import type { WeatherSummary as WeatherSummaryType } from "@/lib/types";

interface Props {
  data: WeatherSummaryType;
}

export default function WeatherSummary({ data }: Props) {
  const riskColor = (t: number) => {
    if (t <= 5) return "text-blue-600";
    if (t <= 15) return "text-teal-600";
    if (t <= 25) return "text-green-600";
    if (t <= 30) return "text-yellow-600";
    return "text-red-600";
  };

  return (
    <div className="card">
      <h2 className="text-sm font-medium text-gray-500 mb-3">今日天气</h2>
      <div className="flex items-end justify-between">
        <div>
          <span className={`text-4xl font-bold ${riskColor(data.temperature)}`}>
            {data.temperature}°
          </span>
          <span className="text-gray-400 text-lg ml-1">C</span>
          <p className="text-gray-500 text-sm mt-1">{data.condition}</p>
        </div>
        <div className="text-right text-sm text-gray-500 space-y-0.5">
          <p>体感 {data.feels_like}°C</p>
          <p>湿度 {data.humidity}%</p>
          <p>{data.wind_direction} {data.wind_speed}km/h</p>
        </div>
      </div>
      <div className="mt-3 flex gap-3 text-xs text-gray-400">
        <span>范围 {data.temperature_range}°C</span>
        {data.precipitation_prob > 0 && <span>降雨 {data.precipitation_prob}%</span>}
        {data.uv_index > 0 && <span>UV {data.uv_index}</span>}
      </div>
    </div>
  );
}
