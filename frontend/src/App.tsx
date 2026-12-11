import { useState, useRef, useEffect, useMemo } from 'react';
import axios from 'axios';
import Markdown from 'react-markdown';
import { Send, Bot, User, Calendar } from 'lucide-react';
import { MessageProcessor } from '@a2ui/web_core/v0_9';
import { A2uiSurface } from '@a2ui/react/v0_9';
import { basicCatalog } from '@a2ui/web_core/v0_9/basic_catalog';
import { CardView } from './CardView';
import { ChartView } from './ChartView';

interface Message {
  role: 'user' | 'assistant';
  type: 'text' | 'a2ui_cards' | 'a2ui_forecast';
  content: any;
}

export default function App() {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', type: 'text', content: 'Привет! Я AI-помощник по складской номенклатуре. Чем могу помочь?' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const [showPeriodPicker, setShowPeriodPicker] = useState(false);
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');

  const sendMessageRef = useRef<(text: string) => void>(() => {});

  const processor = useMemo(() => new MessageProcessor([basicCatalog]), []);
  const [surfaces, setSurfaces] = useState(() => Array.from(processor.model.surfacesMap.values()));

  useEffect(() => {
    const sync = () => setSurfaces(Array.from(processor.model.surfacesMap.values()));
    const subCreated = processor.onSurfaceCreated(sync);
    const subDeleted = processor.onSurfaceDeleted(sync);
    return () => {
      subCreated.unsubscribe();
      subDeleted.unsubscribe();
      processor.dispose();
    };
  }, [processor]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading, surfaces]);

  const sendMessage = async (textToSend?: string) => {
    const messageContent = textToSend || input;
    if (!messageContent.trim() || loading) return;

    if (!textToSend) setInput('');

    const userMsg: Message = { role: 'user', type: 'text', content: messageContent };
    setMessages(prev => [...prev, userMsg]);
    setLoading(true);

    try {
      const response = await axios.post('http://localhost:8000/api/chat', { message: messageContent });
      const data = response.data;

      if (data.type === 'a2ui_messages') {
        processor.processMessages(data.messages);
      } else if (data.type === 'a2ui_forecast_with_buttons') {
        setMessages(prev => [...prev, { role: 'assistant', type: 'a2ui_forecast', content: data.data }]);
      } else if (data.type === 'a2ui' && data.tool_name === 'get_top_products') {
        setMessages(prev => [...prev, { role: 'assistant', type: 'a2ui_cards', content: data.data }]);
      } else {
        setMessages(prev => [...prev, { role: 'assistant', type: 'text', content: data.content || 'Нет ответа' }]);
      }
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', type: 'text', content: 'Ошибка подключения.' }]);
    } finally {
      setLoading(false);
    }
  };

  const handleApplyPeriod = () => {
    if (!startDate || !endDate) return alert("Выберите обе даты!");
    sendMessageRef.current(`Покажи топ товаров с ${startDate} по ${endDate}`);
    setShowPeriodPicker(false);
    setStartDate('');
    setEndDate('');
  };

  const handleCreateOrder = () => {
    sendMessageRef.current("Да, сформируй заявку на эти товары.");
  };

  const handleCancelOrder = () => {
    setMessages(prev => [...prev, { role: 'assistant', type: 'text', content: 'Хорошо, жду новый запрос.' }]);
  };

  sendMessageRef.current = sendMessage;

  return (
    <div className="min-h-screen bg-slate-50 flex justify-center">
      <div className="w-full max-w-4xl bg-white shadow-xl flex flex-col h-screen">
        <header className="bg-[#1e1b4b] text-white p-4 flex items-center gap-3">
          <Bot size={28} />
          <div>
            <h1 className="text-xl font-bold">Sklad-agent</h1>
            <p className="text-indigo-200 text-sm">AI-помощник по складу</p>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50">
          {messages.map((msg, i) => (
            <div key={i} className={`flex gap-4 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
              <div className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${
                msg.role === 'user' ? 'bg-gray-200 text-gray-600' : 'bg-indigo-100 text-indigo-600'
              }`}>
                {msg.role === 'user' ? <User size={20} /> : <Bot size={20} />}
              </div>
              <div className={`max-w-[80%] rounded-2xl p-4 ${
                msg.role === 'user' ? 'bg-indigo-600 text-white rounded-tr-none' : 'bg-white text-gray-800 shadow-sm border border-gray-100 rounded-tl-none w-full'
              }`}>
                {msg.type === 'text' && (
                  <div className="prose prose-sm max-w-none"><Markdown>{msg.content}</Markdown></div>
                )}

                {msg.type === 'a2ui_cards' && (
                  <div className="w-full">
                    <h3 className="font-semibold text-gray-800 mb-4">Топ товаров</h3>
                    {msg.content.map((item: any, idx: number) => (
                      <CardView key={idx} index={idx + 1} title={item.product} value={`${item.sold} шт.`} />
                    ))}
                  </div>
                )}

                {msg.type === 'a2ui_forecast' && (
                  <div className="w-full">
                    <ChartView data={msg.content} type="area" title="Прогноз спроса" />
                    <div className="mt-6 p-4 bg-indigo-50 rounded-xl border border-indigo-100">
                      <p className="font-semibold text-gray-800 mb-4">Сформировать заявку по этим товарам?</p>
                      <div className="flex gap-3">
                        <button onClick={handleCreateOrder} className="bg-[#4f46e5] text-white px-6 py-2 rounded-lg font-medium hover:bg-indigo-700 transition-colors shadow-sm">
                          Да
                        </button>
                        <button onClick={handleCancelOrder} className="bg-gray-200 text-gray-700 px-6 py-2 rounded-lg font-medium hover:bg-gray-300 transition-colors shadow-sm">
                          Нет
                        </button>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}

          <div className="space-y-4">
            {surfaces.map(surface => <A2uiSurface key={surface.id} surface={surface} />)}
          </div>

          {showPeriodPicker && (
            <div className="bg-indigo-50 p-4 rounded-xl border border-indigo-200 shadow-sm flex flex-wrap gap-4 items-end max-w-2xl">
              <div>
                <label className="block text-xs font-semibold text-indigo-900 mb-1">Дата начала</label>
                <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className="bg-white border border-indigo-300 rounded-lg p-2 text-sm" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-indigo-900 mb-1">Дата конца</label>
                <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} className="bg-white border border-indigo-300 rounded-lg p-2 text-sm" />
              </div>
              <button onClick={handleApplyPeriod} className="bg-[#4f46e5] text-white px-6 py-2 rounded-lg font-medium hover:bg-indigo-700 shadow-sm">
                Применить период
              </button>
            </div>
          )}

          {loading && (
            <div className="flex gap-4">
              <div className="w-10 h-10 rounded-full bg-indigo-100 text-indigo-600 flex items-center justify-center"><Bot size={20} /></div>
              <div className="bg-white p-4 rounded-2xl shadow-sm border border-gray-100 rounded-tl-none flex items-center gap-2 text-gray-500">
                <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce delay-100"></div>
                <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </main>

        <footer className="p-4 bg-white border-t border-gray-100">
          <div className="flex gap-3">
            <button onClick={() => setShowPeriodPicker(!showPeriodPicker)} className={`p-3 rounded-xl transition-all shadow-sm flex items-center justify-center ${showPeriodPicker ? 'bg-indigo-100 text-indigo-700' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'}`}>
              <Calendar size={20} />
            </button>
            <input type="text" value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && sendMessage()} placeholder="Например: Покажи топ-5 товаров" className="flex-1 bg-slate-50 border border-gray-200 rounded-xl px-4 py-3 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100 transition-all" />
            <button onClick={() => sendMessage()} disabled={loading || !input.trim()} className="bg-indigo-600 text-white p-3 rounded-xl hover:bg-indigo-700 disabled:opacity-50 transition-all shadow-md flex items-center justify-center">
              <Send size={20} />
            </button>
          </div>
        </footer>
      </div>
    </div>
  );
}