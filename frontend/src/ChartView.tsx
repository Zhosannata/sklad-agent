import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';

interface ChartProps {
  data: any[];
  type?: 'area' | 'bar';
  title?: string;
}

export function ChartView({ data, title = 'График' }: ChartProps) {
  // 1. Получаем список уникальных товаров из данных
  const products = Array.from(new Set(data.map((d: any) => d.product).filter(Boolean))) as string[];

  // 2. Палитра цветов для линий
  const colors = ['#4f46e5', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

  // 3. Если данных нет, показываем заглушку
  if (!data || data.length === 0) {
    return <div className="text-gray-500 italic p-4">Нет данных для построения графика.</div>;
  }

  return (
    <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 mb-4 w-full">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">{title}</h3>
      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
            <defs>
              {products.map((prod, index) => (
                <linearGradient key={prod} id={`color-${index}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={colors[index % colors.length]} stopOpacity={0.8}/>
                  <stop offset="95%" stopColor={colors[index % colors.length]} stopOpacity={0}/>
                </linearGradient>
              ))}
            </defs>
            
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e5e7eb" />
            <XAxis dataKey="date" stroke="#9ca3af" />
            <YAxis stroke="#9ca3af" />
            <Tooltip 
              contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
            />
            <Legend iconType="circle" wrapperStyle={{ paddingTop: '20px' }} />
            
            {/* Рисуем линию для каждого товара */}
            {products.map((prod, index) => (
              <Area
                key={prod}
                type="monotone"
                dataKey="value"
                data={data.filter((d: any) => d.product === prod)}
                name={prod}
                stroke={colors[index % colors.length]}
                fillOpacity={1}
                fill={`url(#color-${index})`}
                strokeWidth={3}
                dot={{ r: 4, strokeWidth: 2, fill: '#fff' }}
                activeDot={{ r: 6 }}
              />
            ))}
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}