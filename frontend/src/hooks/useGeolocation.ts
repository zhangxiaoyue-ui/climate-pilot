"use client";

import { useState, useEffect, useCallback } from "react";

interface GeoState {
  lat: number | null;
  lng: number | null;
  city: string;
  error: string | null;
  loading: boolean;
}

export function useGeolocation() {
  const [state, setState] = useState<GeoState>({
    lat: null,
    lng: null,
    city: "",
    error: null,
    loading: true,
  });

  const detect = useCallback(() => {
    if (!navigator.geolocation) {
      setState((s) => ({ ...s, error: "浏览器不支持定位", loading: false }));
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setState((s) => ({
          ...s,
          lat: pos.coords.latitude,
          lng: pos.coords.longitude,
          loading: false,
        }));
      },
      (err) => {
        // Default to Beijing if denied
        setState((s) => ({
          ...s,
          lat: 39.9042,
          lng: 116.4074,
          city: "北京",
          error: "定位失败，使用默认位置",
          loading: false,
        }));
      },
      { enableHighAccuracy: false, timeout: 5000 }
    );
  }, []);

  useEffect(() => {
    detect();
  }, [detect]);

  return { ...state, detect };
}
