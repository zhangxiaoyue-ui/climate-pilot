"use client";

import type { TravelAdvice as TravelAdviceType } from "@/lib/types";

interface Props {
  data: TravelAdviceType;
}

export default function TravelAdvice({ data }: Props) {
  return (
    <div className="card">
      <div className="flex items-center gap-2 mb-3">
        <h2 className="text-sm font-medium text-gray-500">出行建议</h2>
        <span className={`text-xs px-2 py-0.5 rounded-full ${
          data.suitable
            ? "bg-green-50 text-green-700"
            : "bg-yellow-50 text-yellow-700"
        }`}>
          {data.suitable ? "适宜出行" : "不太适宜"}
        </span>
      </div>

      {data.precautions.length > 0 && (
        <ul className="space-y-1 mb-3">
          {data.precautions.map((p, i) => (
            <li key={i} className="text-sm text-gray-600 flex gap-2">
              <span className="text-yellow-500">!</span> {p}
            </li>
          ))}
        </ul>
      )}

      {data.best_times.length > 0 && (
        <p className="text-xs text-gray-400 mb-2">
          最佳时段: {data.best_times.join(", ")}
        </p>
      )}

      {data.commute_tips && (
        <p className="text-sm text-primary-600 bg-primary-50 px-3 py-2 rounded-lg">
          {data.commute_tips}
        </p>
      )}
    </div>
  );
}
