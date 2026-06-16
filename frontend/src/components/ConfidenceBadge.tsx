"use client";

interface Props {
  confidence: number;
  degraded?: boolean;
}

export default function ConfidenceBadge({ confidence, degraded }: Props) {
  const color = confidence >= 80
    ? "bg-green-50 text-green-700 border-green-200"
    : confidence >= 60
    ? "bg-yellow-50 text-yellow-700 border-yellow-200"
    : "bg-red-50 text-red-700 border-red-200";

  return (
    <div className="flex items-center gap-2">
      <span className={`text-xs px-2 py-0.5 rounded-full border ${color}`}>
        置信度 {confidence}%
      </span>
      {degraded && (
        <span className="text-xs px-2 py-0.5 rounded-full bg-orange-50 text-orange-600 border border-orange-200">
          降级模式
        </span>
      )}
    </div>
  );
}
