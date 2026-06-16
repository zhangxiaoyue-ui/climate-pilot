"use client";

interface Props {
  message: string;
  onRetry?: () => void;
}

export default function ErrorState({ message, onRetry }: Props) {
  return (
    <div className="card text-center py-8">
      <p className="text-3xl mb-3">☁️</p>
      <p className="text-gray-600 mb-1">获取建议失败</p>
      <p className="text-sm text-gray-400 mb-4">{message}</p>
      {onRetry && (
        <button onClick={onRetry} className="btn-primary text-sm px-5 py-2">
          重新获取
        </button>
      )}
    </div>
  );
}
