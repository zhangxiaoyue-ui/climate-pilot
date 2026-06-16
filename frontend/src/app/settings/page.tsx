"use client";

import { useUserProfile } from "@/hooks/useUserProfile";
import ProfileForm from "@/components/ProfileForm";

export default function SettingsPage() {
  const { profile, updateProfile, loading } = useUserProfile();

  if (loading) {
    return (
      <div className="animate-pulse space-y-4">
        <div className="h-6 bg-gray-200 rounded w-24" />
        <div className="h-48 bg-gray-200 rounded-xl" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-gray-800">偏好设置</h1>
        <p className="text-sm text-gray-500 mt-1">
          完善你的画像，获得更精准的穿搭和出行建议
        </p>
      </div>

      <ProfileForm profile={profile} onSave={updateProfile} />

      <div className="card text-sm text-gray-500 space-y-2">
        <h3 className="font-medium text-gray-700">提示</h3>
        <ul className="list-disc list-inside space-y-1 text-xs">
          <li>怕冷程度：怕冷会推荐更厚的衣物（约+3-5°C穿着）</li>
          <li>穿衣风格：影响推荐单品的剪裁和搭配方式</li>
          <li>通勤方式：骑行推荐防风外套，地铁推荐方便穿脱的层次</li>
          <li>主要活动：户外活动会增加防晒/防雨建议权重</li>
        </ul>
      </div>
    </div>
  );
}
