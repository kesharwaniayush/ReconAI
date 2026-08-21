import React, { useState, useEffect } from "react";
import { 
  AlertTriangle, 
  AlertCircle, 
  Check, 
  X, 
  Copy, 
  ShieldAlert, 
  ArrowRight, 
  Sparkles,
  ExternalLink,
  Filter
} from "lucide-react";
import { fetchExceptions, resolveException, formatCurrency } from "../../lib/api";

interface ExceptionsViewProps {
  onOpenExplain: (txnId: string) => void;
  onRefreshSummary: () => void;
}

export const ExceptionsView: React.FC<ExceptionsViewProps> = ({ onOpenExplain, onRefreshSummary }) => {
  const [exceptions, setExceptions] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [severityFilter, setSeverityFilter] = useState<string>("ALL");
  const [actionInProgress, setActionInProgress] = useState<string | null>(null);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  useEffect(() => {
    loadExceptions();
  }, [severityFilter]);

  const loadExceptions = async () => {
    setIsLoading(true);
    try {
      const data = await fetchExceptions(severityFilter !== "ALL" ? severityFilter : undefined);
      setExceptions(data.items);
    } catch (e) {
      console.error("Error fetching exceptions:", e);
    } finally {
      setIsLoading(false);
    }
  };

  const handleAction = async (txnId: string, action: string, notes?: string) => {
    setActionInProgress(txnId);
    try {
      const res = await resolveException(txnId, { action, notes });
      setToastMessage(res.message);
      setTimeout(() => setToastMessage(null), 4000);
      await loadExceptions();
      onRefreshSummary();
    } catch (e) {
      console.error("Error resolving exception:", e);
    } finally {
      setActionInProgress(null);
    }
  };

  const getSeverityBadge = (sev: string) => {
    switch (sev) {
      case "CRITICAL":
        return (
          <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/40 animate-pulse">
            CRITICAL
          </span>
        );
      case "HIGH":
        return (
          <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-orange-500/20 text-orange-300 border border-orange-500/40">
            HIGH
          </span>
        );
      case "MEDIUM":
        return (
          <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40">
            MEDIUM
          </span>
        );
      case "LOW":
      default:
        return (
          <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-blue-500/20 text-blue-300 border border-blue-500/40">
            LOW
          </span>
        );
    }
  };

  return (
    <div className="space-y-5">
      {/* Toast Notification */}
      {toastMessage && (
        <div className="fixed bottom-5 right-5 z-50 p-4 rounded-xl bg-emerald-950 border border-emerald-500 text-emerald-200 shadow-2xl flex items-center space-x-3 text-sm animate-slide-up">
          <Check className="h-5 w-5 text-emerald-400 shrink-0" />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Header & Filter */}
      <div className="glass-panel p-5 rounded-2xl border border-slate-800/80 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <ShieldAlert className="h-6 w-6 text-rose-400" />
            <h1 className="text-xl font-bold text-white">Exception Queue & Human Triage</h1>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Review ambiguous records, tax discrepancies, date lags, and potential duplicate charges requiring human authorization.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <span className="text-xs text-slate-400 flex items-center gap-1">
            <Filter className="h-3.5 w-3.5" />
            Severity:
          </span>
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Severities ({exceptions.length})</option>
            <option value="CRITICAL">Critical Priority</option>
            <option value="HIGH">High Priority</option>
            <option value="MEDIUM">Medium Priority</option>
            <option value="LOW">Low Priority</option>
          </select>
        </div>
      </div>

      {/* Exceptions Grid */}
      {isLoading ? (
        <div className="p-12 text-center text-slate-400 glass-panel rounded-2xl">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500 mb-2"></div>
          <p>Loading exception triage queue...</p>
        </div>
      ) : exceptions.length === 0 ? (
        <div className="p-12 text-center text-slate-400 glass-panel rounded-2xl">
          <Check className="h-12 w-12 text-emerald-400 mx-auto mb-3" />
          <h3 className="text-base font-bold text-white">Exception Queue Cleared!</h3>
          <p className="text-xs text-slate-400 mt-1">All financial discrepancies in this batch have been resolved.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {exceptions.map((exc) => {
            const txn = exc.bank_transaction;
            const inv = exc.matched_invoice;
            const ev = exc.evidence || {};
            const isProcessing = actionInProgress === exc.transaction_id;

            return (
              <div 
                key={exc.transaction_id}
                className={`glass-panel p-5 rounded-2xl border transition-all flex flex-col justify-between ${
                  exc.severity === "CRITICAL"
                    ? "border-rose-500/40 hover:border-rose-500/80 bg-rose-950/10"
                    : "border-slate-800/80 hover:border-slate-700 bg-slate-900/40"
                }`}
              >
                <div>
                  {/* Top Bar: Txn ID, Severity, Status */}
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <span className="font-mono text-sm font-bold text-cyan-400">{exc.transaction_id}</span>
                      {getSeverityBadge(exc.severity || "MEDIUM")}
                    </div>
                    <span className="text-[11px] font-mono text-slate-400 bg-slate-950 px-2 py-0.5 rounded border border-slate-800">
                      {exc.confidence_score.toFixed(0)}% Confidence
                    </span>
                  </div>

                  {/* Vendor & Discrepancy Narrative */}
                  <div className="mt-3">
                    <h3 className="text-base font-extrabold text-white truncate">{txn?.vendor_name || "Unknown Vendor"}</h3>
                    <p className="text-xs text-slate-400 truncate mt-0.5">{txn?.description || "—"}</p>
                  </div>

                  {/* Comparison Box */}
                  <div className="mt-3.5 p-3 rounded-xl bg-slate-950/70 border border-slate-800/80 grid grid-cols-2 gap-3 text-xs">
                    <div>
                      <span className="text-[10px] uppercase tracking-wider text-slate-500 font-semibold block">Bank Transaction</span>
                      <span className="font-bold text-white text-sm block mt-0.5">
                        {txn ? formatCurrency(txn.amount) : "—"}
                      </span>
                      <span className="text-[11px] text-slate-400 block">{txn?.transaction_date}</span>
                    </div>

                    <div className="border-l border-slate-800 pl-3">
                      <span className="text-[10px] uppercase tracking-wider text-slate-500 font-semibold block">Candidate Invoice</span>
                      {inv ? (
                        <>
                          <span className="font-bold text-cyan-300 text-sm block mt-0.5">
                            {formatCurrency(inv.amount)}
                          </span>
                          <span className="text-[11px] text-slate-400 block truncate font-mono">{inv.invoice_id}</span>
                        </>
                      ) : (
                        <span className="text-rose-400 font-medium block mt-1 italic">No Invoice Found</span>
                      )}
                    </div>
                  </div>

                  {/* AI Rationale */}
                  <div className="mt-3 p-2.5 rounded-lg bg-slate-900/90 border border-slate-800 text-xs">
                    <div className="flex items-center space-x-1.5 text-cyan-400 font-semibold text-[11px] mb-1">
                      <Sparkles className="h-3 w-3" />
                      <span>AI Diagnosis</span>
                    </div>
                    <p className="text-slate-300 text-[11px] leading-relaxed">{exc.ai_reason}</p>
                  </div>
                </div>

                {/* Human Review Actions */}
                <div className="mt-4 pt-3 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-2">
                  <button
                    onClick={() => onOpenExplain(exc.transaction_id)}
                    className="text-xs text-cyan-400 hover:text-cyan-300 font-medium flex items-center space-x-1"
                  >
                    <span>Full Evidence</span>
                    <ExternalLink className="h-3 w-3" />
                  </button>

                  <div className="flex items-center space-x-2">
                    {exc.status === "DUPLICATE" ? (
                      <button
                        onClick={() => handleAction(exc.transaction_id, "MARK_DUPLICATE", "Confirmed duplicate debit")}
                        disabled={isProcessing}
                        className="px-3 py-1.5 rounded-lg bg-purple-600 hover:bg-purple-500 text-white text-xs font-semibold flex items-center space-x-1"
                      >
                        <Copy className="h-3 w-3" />
                        <span>Confirm Duplicate</span>
                      </button>
                    ) : (
                      <>
                        <button
                          onClick={() => handleAction(exc.transaction_id, "REJECT", "Rejected candidate match")}
                          disabled={isProcessing}
                          className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-rose-950 hover:text-rose-300 text-slate-300 text-xs font-semibold border border-slate-700 transition-colors flex items-center space-x-1"
                        >
                          <X className="h-3 w-3" />
                          <span>Reject</span>
                        </button>
                        <button
                          onClick={() => handleAction(exc.transaction_id, "APPROVE", "Approved partial match with variance verification")}
                          disabled={isProcessing}
                          className="px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold shadow-md shadow-emerald-600/20 transition-all flex items-center space-x-1"
                        >
                          <Check className="h-3 w-3" />
                          <span>Approve Match</span>
                        </button>
                      </>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
