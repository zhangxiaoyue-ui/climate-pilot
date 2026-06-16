"use client";

import type { StepProgress } from "@/lib/types";

interface Props {
  steps?: StepProgress[];
}

const STEP_ORDER = ["weather", "risk", "memory", "outfit", "critic"];

export default function LoadingState({ steps = [] }: Props) {
  // If no streaming steps yet, show skeleton
  if (steps.length === 0) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="card">
          <div className="h-4 bg-gray-200 rounded w-20 mb-3" />
          <div className="flex justify-between">
            <div>
              <div className="h-10 bg-gray-200 rounded w-24 mb-2" />
              <div className="h-4 bg-gray-200 rounded w-16" />
            </div>
            <div className="space-y-1">
              <div className="h-4 bg-gray-200 rounded w-28" />
              <div className="h-4 bg-gray-200 rounded w-24" />
              <div className="h-4 bg-gray-200 rounded w-20" />
            </div>
          </div>
        </div>
        <div className="card">
          <div className="h-4 bg-gray-200 rounded w-24 mb-4" />
          <div className="grid grid-cols-2 gap-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i}>
                <div className="h-3 bg-gray-200 rounded w-10 mb-2" />
                <div className="h-6 bg-gray-200 rounded w-20" />
              </div>
            ))}
          </div>
        </div>
        <p className="text-center text-sm text-gray-400 mt-4">AI 正在分析天气和你的偏好...</p>
      </div>
    );
  }

  const stepMap = new Map(steps.map((s) => [s.step, s]));

  // Only show steps that the backend has started reporting
  const activeKeys = STEP_ORDER.filter((key) => stepMap.has(key));
  const doneCount = activeKeys.filter((key) => stepMap.get(key)?.status === "done").length;
  const total = activeKeys.length || 1;

  return (
    <div className="card space-y-3">
      <h3 className="text-sm font-medium text-gray-500 mb-3">AI 分析进度</h3>
      {activeKeys.map((key) => {
        const step = stepMap.get(key)!;
        const label = step.label;
        const status = step.status;
        const latency = step.latencyMs;

        return (
          <div key={key} className="flex items-center gap-3">
            <div className="flex-shrink-0 w-5 h-5">
              {status === "done" && (
                <svg className="w-5 h-5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                </svg>
              )}
              {status === "running" && (
                <svg className="w-5 h-5 text-primary-500 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
              )}
            </div>

            <span className={`text-sm flex-1 ${
              status === "running" ? "text-primary-700 font-medium" : "text-gray-700"
            }`}>
              {label}
            </span>

            {latency !== undefined && status === "done" && (
              <span className="text-xs text-gray-400">{latency}ms</span>
            )}
          </div>
        );
      })}

      {/* Overall progress */}
      <div className="mt-4 pt-3 border-t border-gray-100">
        <div className="flex items-center gap-2">
          <div className="flex-1 bg-gray-200 rounded-full h-1.5">
            <div
              className="bg-primary-500 h-1.5 rounded-full transition-all duration-500"
              style={{ width: `${(doneCount / total) * 100}%` }}
            />
          </div>
          <span className="text-xs text-gray-400">{doneCount}/{total}</span>
        </div>
      </div>
    </div>
  );
}
