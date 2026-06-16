"use client";

import { useState, useEffect, useCallback } from "react";
import type { UserProfile } from "@/lib/types";
import { fetchUserProfile, saveUserProfile, getToken } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";

const STORAGE_KEY = "climatepilot_user_id";

function getAnonymousId(): string {
  if (typeof window === "undefined") return "";
  let id = localStorage.getItem(STORAGE_KEY);
  if (!id) {
    id = "user-" + Math.random().toString(36).slice(2, 10);
    localStorage.setItem(STORAGE_KEY, id);
  }
  return id;
}

const DEFAULT_PROFILE: UserProfile = {
  user_id: "",
  gender: "other",
  city: "",
  cold_tolerance: "medium",
  dress_style: "casual",
  commute_type: "subway",
  activity: "office",
};

export function useUserProfile() {
  const { user, isAuthenticated, loading: authLoading } = useAuth();
  const [profile, setProfile] = useState<UserProfile>({ ...DEFAULT_PROFILE });
  const [userId, setUserId] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (authLoading) return;

    if (isAuthenticated && user) {
      // Use authenticated user data
      const id = user.user_id;
      setUserId(id);
      setProfile({
        user_id: id,
        gender: user.gender as UserProfile["gender"],
        city: user.city || "",
        cold_tolerance: user.cold_tolerance as UserProfile["cold_tolerance"],
        dress_style: user.dress_style as UserProfile["dress_style"],
        commute_type: user.commute_type as UserProfile["commute_type"],
        activity: user.activity as UserProfile["activity"],
      });
      setLoading(false);
    } else {
      // Anonymous user
      const id = getAnonymousId();
      setUserId(id);
      fetchUserProfile(id).then((saved) => {
        if (saved) {
          setProfile({ ...saved, user_id: id });
        } else {
          setProfile((p) => ({ ...p, user_id: id }));
        }
        setLoading(false);
      });
    }
  }, [user, isAuthenticated, authLoading]);

  const updateProfile = useCallback(async (updates: Partial<UserProfile>) => {
    const updated = { ...profile, ...updates, user_id: userId };
    setProfile(updated);
    try {
      await saveUserProfile(updated);
    } catch {
      localStorage.setItem("climatepilot_profile", JSON.stringify(updated));
    }
  }, [profile, userId]);

  return { profile, userId, loading, updateProfile };
}
