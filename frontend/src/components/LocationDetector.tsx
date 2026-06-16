"use client";

interface Props {
  city: string;
  loading: boolean;
  error: string | null;
  onRetry: () => void;
}

export default function LocationDetector({ city, loading, error, onRetry }: Props) {
  return (
    <div className="flex items-center gap-2 text-sm">
      <span className="text-gray-400">📍</span>
      {loading ? (
        <span className="text-gray-400">定位中...</span>
      ) : city ? (
        <span className="text-gray-700 font-medium">{city}</span>
      ) : (
        <span className="text-gray-400">未知位置</span>
      )}
      {error && (
        <button
          onClick={onRetry}
          className="text-xs text-primary-600 hover:underline"
        >
          重新定位
        </button>
      )}
    </div>
  );
}
