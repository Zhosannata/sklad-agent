import { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import Markdown from 'react-markdown';
import { Send, Bot, User } from 'lucide-react';
import { ChartView } from './ChartView';
import { CardView } from './CardView';

interface Message {
  role: 'user' | 'assistant';
  type: 'text' | 'a2ui_chart' | 'a2ui_cards';
  content: any;
  title?: string;
}

export default function App() {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', type: 'text', content: 'Привет! Я AI-помощник по складской номенклатуре. Чем могу помочь?' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMsg: Message = { role: 'user', type: 'text', content: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const response = await axios.post('http://localhost:8000/api/chat', {
        message: userMsg.content
      });

      const data = response.data;
      
      if (data.type === 'a2ui') {
        if (data.tool_name === 'forecast_sales') {
          setMessages(prev => [...prev, {
            role: 'assistant',
            type: 'a2ui_chart',
            content: data.data,
            title: 'Прогноз продаж'
          }]);
        } else if (data.tool_name === 'get_top_products') {
          setMessages(prev => [...prev, {
            role: 'assistant',
            type: 'a2ui_cards',
            content: data.data
          }]);
        }
      } else {
        setMessages(prev => [...prev, {
          role: 'assistant',
          type: 'text',
          content: data.content
        }]);
      }
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        type: 'text',
        content: 'Произошла ошибка при подключении к серверу.'
      }]);
    } finally {
      setLoading(false);
    }
  };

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
                msg.role === 'user' 
                  ? 'bg-indigo-600 text-white rounded-tr-none' 
                  : 'bg-white text-gray-800 shadow-sm border border-gray-100 rounded-tl-none w-full'
              }`}>
                
                {msg.type === 'text' && (
                  <div className="prose prose-sm max-w-none">
                    <Markdown>{msg.content}</Markdown>
                  </div>
                )}

                {msg.type === 'a2ui_chart' && (
                  <ChartView data={msg.content} type="area" title={msg.title || 'График'} />
                )}

                {msg.type === 'a2ui_cards' && (
                  <div className="w-full">
                    <h3 className="font-semibold text-gray-800 mb-4">Топ-5 товаров по продажам</h3>
                    {msg.content.map((item: any, idx: number) => (
                      <CardView 
                        key={idx}
                        index={idx + 1}
                        title={item.product}
                        value={`${item.sold} шт.`}
                      />
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="flex gap-4">
              <div className="w-10 h-10 rounded-full bg-indigo-100 text-indigo-600 flex items-center justify-center">
                <Bot size={20} />
              </div>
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
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
              placeholder="Например: Покажи топ-5 товаров"
              className="flex-1 bg-slate-50 border border-gray-200 rounded-xl px-4 py-3 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100 transition-all"
            />
            <button
              onClick={sendMessage}
              disabled={loading || !input.trim()}
              className="bg-indigo-600 text-white p-3 rounded-xl hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-md flex items-center justify-center"
            >
              <Send size={20} />
            </button>
          </div>
        </footer>

      </div>
    </div>
  );
}