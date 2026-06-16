"use client";

import { useState } from "react";
import { submitFeedback } from "@/lib/api";

interface Props {
  sessionId: string;
}

export default function FeedbackWidget({ sessionId }: Props) {
  const [rating, setRating] = useState<number | null>(null);
  const [comment, setComment] = useState("");
  const [submitted, setSubmitted] = useState(false);

  const handleRate = async (r: number) => {
    setRating(r);
    try {
      await submitFeedback(sessionId, r, comment);
      setSubmitted(true);
    } catch {
      // Silent fail for feedback
    }
  };

  if (submitted) {
    return (
      <div className="card text-center text-sm text-green-600">
        感谢反馈! 我们会持续优化建议质量。
      </div>
    );
  }

  return (
    <div className="card">
      <h3 className="text-sm font-medium text-gray-500 mb-3">这个建议有用吗?</h3>
      <div className="flex gap-3 mb-2">
        {[1, 2, 3, 4, 5].map((r) => (
          <button
            key={r}
            onClick={() => handleRate(r)}
            className={`w-10 h-10 rounded-full text-lg transition-all ${
              rating === r
                ? "bg-primary-600 text-white scale-110"
                : "bg-gray-100 text-gray-400 hover:bg-gray-200"
            }`}
          >
            {r <= 3 ? "👍" : "🌟"}
          </button>
        ))}
      </div>
      <p className="text-xs text-gray-400">
        {rating && rating <= 2 ? "不满意" : rating === 3 ? "一般" : "满意"}
        {rating && ` (${rating}/5)`}
      </p>
    </div>
  );
}
