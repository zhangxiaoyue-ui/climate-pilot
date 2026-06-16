"use client";

import { useState, useCallback, useRef } from "react";
import type { AdviceResponse, LoadingState, StepProgress } from "@/lib/types";
import { fetchAdviceStream } from "@/lib/api";

export function useAdvice() {
  const [state, setState] = useState<LoadingState>("idle");
  const [data, setData] = useState<AdviceResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [steps, setSteps] = useState<StepProgress[]>([]);
  const abortRef = useRef<AbortController | null>(null);

  const getAdvice = useCallback(async (params: {
    user_id: string;
    lat: number;
    lng: number;
    date: string;
    city: string;
  }) => {
    setState("loading");
    setError(null);
    setSteps([]);
    setData(null);

    await fetchAdviceStream(params, {
      onProgress: (event) => {
        setSteps((prev) => {
          const idx = prev.findIndex((s) => s.step === event.step);
          if (idx >= 0) {
            const updated = [...prev];
            updated[idx] = {
              step: event.step,
              status: event.status,
              label: event.label,
              latencyMs: event.latency_ms,
              confidence: event.confidence,
            };
            return updated;
          }
          return [
            ...prev,
            {
              step: event.step,
              status: event.status,
              label: event.label,
              latencyMs: event.latency_ms,
              confidence: event.confidence,
            },
          ];
        });
      },
      onResult: (result) => {
        setData(result);
        setState("success");
      },
      onError: (msg) => {
        setError(msg);
        setState("error");
      },
    });
  }, []);

  const reset = useCallback(() => {
    setState("idle");
    setData(null);
    setError(null);
    setSteps([]);
  }, []);

  return { state, data, error, steps, getAdvice, reset };
}
