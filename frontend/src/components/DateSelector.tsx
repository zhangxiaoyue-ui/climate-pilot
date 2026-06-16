"use client";

interface Props {
  date: string;
  onChange: (date: string) => void;
}

export default function DateSelector({ date, onChange }: Props) {
  const today = new Date().toISOString().slice(0, 10);

  return (
    <div className="flex items-center gap-2">
      <input
        type="date"
        value={date}
        min={today}
        onChange={(e) => onChange(e.target.value)}
        className="border border-gray-200 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-primary-200"
      />
    </div>
  );
}
