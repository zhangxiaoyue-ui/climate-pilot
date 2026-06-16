"use client";

import type { OutfitAdvice as OutfitAdviceType } from "@/lib/types";

interface Props {
  data: OutfitAdviceType;
}

const Section = ({ label, value }: { label: string; value: string }) => (
  <div>
    <p className="text-xs text-gray-400 mb-1">{label}</p>
    <p className="text-lg font-medium text-gray-800">{value}</p>
  </div>
);

export default function OutfitAdvice({ data }: Props) {
  return (
    <div className="card">
      <h2 className="text-sm font-medium text-gray-500 mb-4">今日穿搭建议</h2>

      <div className="grid grid-cols-2 gap-4">
        <Section label="上身" value={data.top} />
        <Section label="下身" value={data.bottom} />
        {data.outerwear && <Section label="外套" value={data.outerwear} />}
        <Section label="鞋子" value={data.shoes} />
      </div>

      {data.accessories.length > 0 && (
        <div className="mt-3">
          <p className="text-xs text-gray-400 mb-1">配饰</p>
          <div className="flex gap-2 flex-wrap">
            {data.accessories.map((a, i) => (
              <span key={i} className="text-sm bg-gray-100 px-2 py-0.5 rounded-full text-gray-600">
                {a}
              </span>
            ))}
          </div>
        </div>
      )}

      {data.carry.length > 0 && (
        <div className="mt-3">
          <p className="text-xs text-gray-400 mb-1">建议携带</p>
          <div className="flex gap-2 flex-wrap">
            {data.carry.map((c, i) => (
              <span key={i} className="text-sm bg-primary-50 px-2 py-0.5 rounded-full text-primary-700">
                {c}
              </span>
            ))}
          </div>
        </div>
      )}

      {data.reasoning && (
        <p className="mt-3 text-sm text-gray-500 border-t pt-3">{data.reasoning}</p>
      )}
    </div>
  );
}
