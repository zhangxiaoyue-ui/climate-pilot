"use client";

import type { RiskAlert as RiskAlertType } from "@/lib/types";

interface Props {
  data: RiskAlertType;
}

const levelConfig = {
  low: { bg: "bg-gray-50", border: "border-gray-200", text: "text-gray-600", label: "低风险" },
  medium: { bg: "bg-yellow-50", border: "border-yellow-200", text: "text-yellow-700", label: "注意" },
  high: { bg: "bg-orange-50", border: "border-orange-200", text: "text-orange-700", label: "谨慎" },
  severe: { bg: "bg-red-50", border: "border-red-200", text: "text-red-700", label: "危险" },
};

const severityBar = (s: number) => {
  return (
    <div className="flex gap-0.5">
      {[1, 2, 3, 4, 5].map((i) => (
        <div
          key={i}
          className={`w-2 h-2 rounded-full ${i <= s ? "bg-red-400" : "bg-gray-200"}`}
        />
      ))}
    </div>
  );
};

export default function RiskAlert({ data }: Props) {
  const config = levelConfig[data.level] || levelConfig.low;

  if (!data.items || data.items.length === 0) {
    return (
      <div className="card">
        <h2 className="text-sm font-medium text-gray-500 mb-2">风险提醒</h2>
        <p className="text-sm text-green-600">今日无明显风险，放心出行</p>
      </div>
    );
  }

  return (
    <div className={`card ${config.bg} border ${config.border}`}>
      <div className="flex items-center gap-2 mb-3">
        <h2 className="text-sm font-medium text-gray-500">风险提醒</h2>
        <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${config.bg} ${config.text}`}>
          {config.label}
        </span>
      </div>
      <ul className="space-y-2">
        {data.items.map((item, i) => (
          <li key={i} className="flex items-start gap-2">
            <div className="mt-0.5">{severityBar(item.severity)}</div>
            <div>
              <p className="text-sm text-gray-700">{item.description}</p>
              <p className="text-xs text-gray-400">
                {item.time_window === "all_day" ? "全天" :
                 item.time_window === "morning" ? "上午" :
                 item.time_window === "afternoon" ? "下午" : "晚间"}
              </p>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
