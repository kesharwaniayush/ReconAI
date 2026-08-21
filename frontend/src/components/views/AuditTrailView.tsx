import React, { useState, useEffect } from "react";
import { 
  History, 
  User, 
  Bot, 
  ShieldCheck, 
  Filter, 
  Search, 
  Clock,
  ArrowRight
} from "lucide-react";
import { AuditLog } from "../../types/recon";
import { fetchAuditLogs } from "../../lib/api";

export const AuditTrailView: React.FC = () => {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [actorFilter, setActorFilter] = useState<string>("ALL");
  const [search, setSearch] = useState<string>("");

  useEffect(() => {
    loadLogs();
  }, []);

  const loadLogs = async () => {
    setIsLoading(true);
    try {
      const data = await fetchAuditLogs(150);
      setLogs(data);
    } catch (e) {
      console.error("Error loading audit logs:", e);
    } finally {
      setIsLoading(false);
    }
  };

  const filteredLogs = logs.filter((log) => {
    if (actorFilter !== "ALL" && log.actor !== actorFilter) return false;
    if (search) {
      const s = search.toLowerCase();
      return (
        log.transaction_id.toLowerCase().includes(s) ||
        (log.invoice_id && log.invoice_id.toLowerCase().includes(s)) ||
        log.reason.toLowerCase().includes(s) ||
        log.action_type.toLowerCase().includes(s)
      );
    }
    return true;
  });

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="glass-panel p-5 rounded-2xl border border-slate-800/80 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <History className="h-6 w-6 text-cyan-400" />
            <h1 className="text-xl font-bold text-white">Immutable Audit Trail & Activity Log</h1>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Complete traceability of all AI decisions, rule activations, and human-in-the-loop overrides.
          </p>
        </div>

        <div className="flex items-center space-x-3 w-full sm:w-auto">
          {/* Search */}
          <div className="relative flex-1 sm:w-64">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-slate-400" />
            <input
              type="text"
              placeholder="Search logs..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-3 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
            />
          </div>

          {/* Actor Filter */}
          <select
            value={actorFilter}
            onChange={(e) => setActorFilter(e.target.value)}
            className="px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Actors</option>
            <option value="SYSTEM_AI">AI Engine</option>
            <option value="HUMAN_REVIEWER">Human Reviewer</option>
          </select>
        </div>
      </div>

      {/* Logs Table */}
      <div className="glass-panel rounded-2xl border border-slate-800/80 overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-900/80 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                <th className="py-3.5 px-4">Timestamp (UTC)</th>
                <th className="py-3.5 px-4">Transaction ID</th>
                <th className="py-3.5 px-4">Actor</th>
                <th className="py-3.5 px-4">Action</th>
                <th className="py-3.5 px-4">Method & Confidence</th>
                <th className="py-3.5 px-4">Decision & Rationale</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-xs">
              {isLoading ? (
                <tr>
                  <td colSpan={6} className="py-12 text-center text-slate-400">
                    <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500 mb-2"></div>
                    <p>Loading audit timeline...</p>
                  </td>
                </tr>
              ) : filteredLogs.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-12 text-center text-slate-400">
                    No audit records match your filters.
                  </td>
                </tr>
              ) : (
                filteredLogs.map((log) => {
                  const isHuman = log.actor.includes("HUMAN");
                  return (
                    <tr key={log.id} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-3 px-4 font-mono text-slate-400 whitespace-nowrap text-[11px]">
                        {log.timestamp ? new Date(log.timestamp).toLocaleTimeString() : "—"}
                      </td>

                      <td className="py-3 px-4 font-mono font-bold text-cyan-400 whitespace-nowrap">
                        {log.transaction_id}
                        {log.invoice_id && (
                          <span className="block text-[10px] text-slate-400 font-normal">
                            Inv: {log.invoice_id}
                          </span>
                        )}
                      </td>

                      <td className="py-3 px-4 whitespace-nowrap">
                        <span className={`inline-flex items-center space-x-1 px-2 py-0.5 rounded-full text-[11px] font-semibold ${
                          isHuman
                            ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
                            : "bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"
                        }`}>
                          {isHuman ? <User className="h-3 w-3 mr-1" /> : <Bot className="h-3 w-3 mr-1" />}
                          <span>{log.actor}</span>
                        </span>
                      </td>

                      <td className="py-3 px-4 font-mono text-xs font-semibold text-slate-200 whitespace-nowrap">
                        {log.action_type}
                      </td>

                      <td className="py-3 px-4 whitespace-nowrap">
                        <div className="text-slate-300 font-medium">{log.matching_method}</div>
                        <div className="text-[11px] font-mono text-slate-400">{log.confidence.toFixed(1)}% score</div>
                      </td>

                      <td className="py-3 px-4 max-w-md">
                        <div className="flex items-center space-x-1.5 mb-0.5">
                          <span className={`font-bold ${
                            log.new_status === "MATCHED" ? "text-emerald-400" : log.new_status === "PARTIAL_MATCH" ? "text-amber-400" : "text-rose-400"
                          }`}>
                            {log.new_status}
                          </span>
                          {log.previous_status && log.previous_status !== "UNPROCESSED" && (
                            <span className="text-[10px] text-slate-500">
                              (was {log.previous_status})
                            </span>
                          )}
                        </div>
                        <p className="text-slate-300 text-[11px] leading-relaxed line-clamp-2">
                          {log.reason}
                        </p>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
