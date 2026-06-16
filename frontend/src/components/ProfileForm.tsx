"use client";

import { useState } from "react";
import type { UserProfile } from "@/lib/types";

interface Props {
  profile: UserProfile;
  onSave: (updates: Partial<UserProfile>) => void;
}

const Select = ({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: string;
  options: { value: string; label: string }[];
  onChange: (v: string) => void;
}) => (
  <div>
    <label className="text-xs text-gray-400 mb-1 block">{label}</label>
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-200"
    >
      {options.map((o) => (
        <option key={o.value} value={o.value}>
          {o.label}
        </option>
      ))}
    </select>
  </div>
);

export default function ProfileForm({ profile, onSave }: Props) {
  const [saved, setSaved] = useState(false);

  const handleChange = (field: keyof UserProfile, value: string) => {
    onSave({ [field]: value });
    setSaved(true);
    setTimeout(() => setSaved(false), 1500);
  };

  return (
    <div className="card space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-medium text-gray-500">用户画像</h2>
        {saved && <span className="text-xs text-green-600">已保存</span>}
      </div>

      <p className="text-xs text-gray-400">
        完善画像可获得更精准的穿搭建议
      </p>

      <Select
        label="性别"
        value={profile.gender}
        options={[
          { value: "male", label: "男性" },
          { value: "female", label: "女性" },
          { value: "other", label: "其他" },
        ]}
        onChange={(v) => handleChange("gender", v as UserProfile["gender"])}
      />

      <Select
        label="怕冷程度"
        value={profile.cold_tolerance}
        options={[
          { value: "low", label: "怕冷" },
          { value: "medium", label: "一般" },
          { value: "high", label: "耐寒" },
        ]}
        onChange={(v) => handleChange("cold_tolerance", v as UserProfile["cold_tolerance"])}
      />

      <Select
        label="穿衣风格"
        value={profile.dress_style}
        options={[
          { value: "casual", label: "休闲舒适" },
          { value: "street", label: "街头潮流" },
          { value: "business", label: "商务简约" },
          { value: "minimalist", label: "极简基础" },
          { value: "sporty", label: "运动机能" },
        ]}
        onChange={(v) => handleChange("dress_style", v as UserProfile["dress_style"])}
      />

      <Select
        label="通勤方式"
        value={profile.commute_type}
        options={[
          { value: "walking", label: "步行" },
          { value: "subway", label: "地铁/公交" },
          { value: "driving", label: "开车" },
          { value: "biking", label: "骑行" },
        ]}
        onChange={(v) => handleChange("commute_type", v as UserProfile["commute_type"])}
      />

      <Select
        label="主要活动"
        value={profile.activity}
        options={[
          { value: "office", label: "办公室" },
          { value: "outdoor", label: "户外" },
          { value: "mixed", label: "室内外混合" },
          { value: "social", label: "社交聚会" },
        ]}
        onChange={(v) => handleChange("activity", v as UserProfile["activity"])}
      />
    </div>
  );
}
