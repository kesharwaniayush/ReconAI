import React, { useState, useRef, useEffect } from "react";
import { 
  Send, 
  Bot, 
  User, 
  Sparkles, 
  ExternalLink, 
  HelpCircle, 
  DollarSign, 
  AlertTriangle, 
  BarChart2, 
  RefreshCw 
} from "lucide-react";
import { ChatMessage } from "../../types/recon";
import { sendChatMessage } from "../../lib/api";

interface FinanceControllerChatViewProps {
  onOpenExplain: (txnId: string) => void;
}

export const FinanceControllerChatView: React.FC<FinanceControllerChatViewProps> = ({ onOpenExplain }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "assistant",
      content: `### 👋 Welcome to ReconAI Financial Controller

I am connected to your live reconciliation database. I can answer quantitative questions about the active batch, diagnose specific exceptions, analyze vendor risk exposure, and calculate capital balances with zero hallucinations.

**Try asking me:**
- *"Why was TXN-1042 not matched?"*
- *"Show all high-value exceptions"*
- *"Which vendors have the most discrepancies?"*
- *"What is causing most reconciliation failures?"*
- *"How much money is currently unresolved?"*`,
      timestamp: new Date().toLocaleTimeString()
    }
  ]);
  const [inputQuery, setInputQuery] = useState<string>("");
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const samplePrompts = [
    "Why was TXN-1042 not matched?",
    "Show all high-value exceptions",
    "Which vendors have the most discrepancies?",
    "What is causing most reconciliation failures?",
    "How much money is currently unresolved?",
    "What is the measured precision and recall?"
  ];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSendMessage = async (queryText?: string) => {
    const q = (queryText || inputQuery).trim();
    if (!q || isLoading) return;

    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      content: q,
      timestamp: new Date().toLocaleTimeString()
    };

    setMessages((prev) => [...prev, userMsg]);
    if (!queryText) setInputQuery("");
    setIsLoading(true);

    try {
      const history = messages.slice(-6).map(m => ({ role: m.role, content: m.content }));
      const resp = await sendChatMessage(q, history);

      const botMsg: ChatMessage = {
        id: `bot-${Date.now()}`,
        role: "assistant",
        content: resp.answer,
        timestamp: new Date().toLocaleTimeString(),
        referenced_transactions: resp.referenced_transactions,
        calculated_data: resp.calculated_data
      };

      setMessages((prev) => [...prev, botMsg]);
    } catch (e) {
      console.error("Error sending message:", e);
      const errMsg: ChatMessage = {
        id: `err-${Date.now()}`,
        role: "assistant",
        content: "⚠️ An error occurred while querying the controller database. Please verify the backend service is running.",
        timestamp: new Date().toLocaleTimeString()
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-140px)] glass-panel rounded-2xl border border-slate-800/80 overflow-hidden shadow-2xl">
      {/* Chat Header */}
      <div className="p-4 border-b border-slate-800 bg-slate-950/80 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="h-9 w-9 rounded-xl bg-gradient-to-tr from-cyan-600 to-emerald-500 flex items-center justify-center shadow-md shadow-cyan-500/20">
            <Bot className="h-5 w-5 text-white" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-bold text-white text-sm">Finance Controller AI</span>
              <span className="px-2 py-0.2 rounded-full text-[10px] font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                Grounded Engine
              </span>
            </div>
            <p className="text-[11px] text-slate-400">Direct SQL & statistical aggregation over live database</p>
          </div>
        </div>

        <button
          onClick={() => setMessages([messages[0]])}
          className="text-xs text-slate-400 hover:text-slate-200 transition-colors"
        >
          Clear Chat
        </button>
      </div>

      {/* Messages Scroll Area */}
      <div className="flex-1 p-5 overflow-y-auto space-y-4">
        {messages.map((msg) => {
          const isUser = msg.role === "user";
          return (
            <div
              key={msg.id}
              className={`flex items-start space-x-3 ${isUser ? "flex-row-reverse space-x-reverse" : ""}`}
            >
              <div
                className={`h-8 w-8 rounded-xl flex items-center justify-center shrink-0 ${
                  isUser
                    ? "bg-cyan-600 text-white"
                    : "bg-slate-900 border border-slate-800 text-cyan-400"
                }`}
              >
                {isUser ? <User className="h-4 w-4" /> : <Sparkles className="h-4 w-4" />}
              </div>

              <div
                className={`max-w-2xl rounded-2xl p-4 text-xs leading-relaxed ${
                  isUser
                    ? "bg-gradient-to-r from-cyan-600 to-blue-600 text-white shadow-md"
                    : "glass-panel border border-slate-800 text-slate-200"
                }`}
              >
                {/* Render markdown-style content */}
                <div 
                  className="prose prose-invert prose-xs max-w-none space-y-2"
                  dangerouslySetInnerHTML={{
                    __html: msg.content
                      .replace(/### (.*)/g, '<h3 class="text-sm font-bold text-white mt-2 mb-1">$1</h3>')
                      .replace(/#### (.*)/g, '<h4 class="text-xs font-semibold text-cyan-300 mt-2 mb-1">$1</h4>')
                      .replace(/\*\*(.*?)\*\*/g, '<strong class="text-white font-bold">$1</strong>')
                      .replace(/\*(.*?)\*/g, '<em class="text-slate-300">$1</em>')
                      .replace(/`([^`]+)`/g, '<code class="px-1.5 py-0.5 rounded bg-slate-900 text-cyan-300 font-mono text-[11px] border border-slate-800">$1</code>')
                      .replace(/\n\n/g, '<br/><br/>')
                      .replace(/\| (.*) \|/g, (match) => {
                        // basic table line replace
                        return `<div class="font-mono text-[11px] bg-slate-950/60 p-1 rounded my-0.5">${match}</div>`;
                      })
                  }}
                />

                {/* Referenced Transaction Chips */}
                {msg.referenced_transactions && msg.referenced_transactions.length > 0 && (
                  <div className="mt-3 pt-2.5 border-t border-slate-800/80 flex flex-wrap items-center gap-1.5">
                    <span className="text-[10px] text-slate-400 font-medium">Referenced:</span>
                    {msg.referenced_transactions.map((id) => (
                      <button
                        key={id}
                        onClick={() => onOpenExplain(id)}
                        className="px-2 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800/60 hover:bg-cyan-900 text-[11px] font-mono font-bold flex items-center space-x-1 transition-colors"
                      >
                        <span>{id}</span>
                        <ExternalLink className="h-2.5 w-2.5" />
                      </button>
                    ))}
                  </div>
                )}

                <div className="text-[10px] text-slate-400 mt-1 text-right">
                  {msg.timestamp}
                </div>
              </div>
            </div>
          );
        })}

        {isLoading && (
          <div className="flex items-start space-x-3">
            <div className="h-8 w-8 rounded-xl bg-slate-900 border border-slate-800 text-cyan-400 flex items-center justify-center shrink-0">
              <RefreshCw className="h-4 w-4 animate-spin" />
            </div>
            <div className="glass-panel p-3.5 rounded-2xl border border-slate-800 text-xs text-slate-400 flex items-center space-x-2">
              <span className="animate-pulse">Analyzing reconciliation database & calculating figures...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Prompt Pills */}
      <div className="px-4 py-2 bg-slate-950/90 border-t border-slate-800/80 flex items-center space-x-2 overflow-x-auto">
        <span className="text-[10px] text-slate-500 font-semibold uppercase tracking-wider shrink-0">Suggestions:</span>
        {samplePrompts.map((prompt) => (
          <button
            key={prompt}
            onClick={() => handleSendMessage(prompt)}
            disabled={isLoading}
            className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 hover:border-cyan-500/50 hover:bg-slate-850 text-slate-300 text-[11px] whitespace-nowrap transition-colors disabled:opacity-50"
          >
            {prompt}
          </button>
        ))}
      </div>

      {/* Input Box */}
      <div className="p-3 bg-slate-950 border-t border-slate-800">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSendMessage();
          }}
          className="flex items-center space-x-2"
        >
          <input
            type="text"
            placeholder="Ask the Controller about transactions, discrepancies, unresolved balances, or match rates..."
            value={inputQuery}
            onChange={(e) => setInputQuery(e.target.value)}
            className="flex-1 px-4 py-2.5 rounded-xl bg-slate-900 border border-slate-800 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 transition-colors"
          />
          <button
            type="submit"
            disabled={isLoading || !inputQuery.trim()}
            className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white text-xs font-bold shadow-md shadow-cyan-500/20 transition-all flex items-center space-x-1.5 active:scale-95 disabled:opacity-50"
          >
            <span>Send</span>
            <Send className="h-3.5 w-3.5" />
          </button>
        </form>
      </div>
    </div>
  );
};
