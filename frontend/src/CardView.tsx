interface CardProps {
  title: string;
  value: string;
  index: number;
}

export function CardView({ title, value, index }: CardProps) {
  return (
    <div className="flex justify-between items-center bg-white p-4 rounded-lg border-2 border-blue-100 hover:border-blue-400 transition-colors shadow-sm mb-3">
      <div className="flex items-center gap-3">
        <span className="flex items-center justify-center w-8 h-8 rounded-full bg-blue-50 text-blue-600 font-bold text-sm">
          {index}
        </span>
        <span className="font-medium text-gray-800">{title}</span>
      </div>
      <span className="font-bold text-blue-600 bg-blue-50 px-3 py-1 rounded-md">{value}</span>
    </div>
  );
}