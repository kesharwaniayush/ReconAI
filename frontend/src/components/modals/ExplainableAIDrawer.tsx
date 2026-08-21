import React, { useState, useEffect } from "react";
import { 
  X, 
  CheckCircle2, 
  AlertTriangle, 
  AlertCircle, 
  Sparkles, 
  Check, 
  Copy, 
  Building2, 
  Receipt, 
  BookOpen, 
  ArrowRight,
  ShieldCheck
} from "lucide-react";
import { fetchTransactionDetail, resolveException, formatCurrency } from "../../lib/api";

interface ExplainableAIDrawerProps {
  txnId: string | null;
  onClose: () => void;
  onRefresh: () => void;
}

export const ExplainableAIDrawer: React.FC<ExplainableAIDrawerProps> = ({ txnId, onClose, onRefresh }) => {
  const [data, setData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [selectedInvoiceId, setSelectedInvoiceId] = useState<string>("");
  const [resolutionNotes, setResolutionNotes] = useState<string>("");
  const [isSaving, setIsSaving] = useState<boolean>(false);

  useEffect(() => {
    if (txnId) {
      loadDetail(txnId);
    }
  }, [txnId]);

  const loadDetail = async (id: string) => {
    setIsLoading(true);
    try {
      const res = await fetchTransactionDetail(id);
      setData(res);
      setSelectedInvoiceId(res.invoice_id || "");
    } catch (e) {
      console.error("Error loading transaction detail:", e);
    } finally {
      setIsLoading(false);
    }
  };

  const handleAction = async (action: string) => {
    if (!txnId) return;
    setIsSaving(true);
    try {
      await resolveException(txnId, {
        action,
        invoice_id: selectedInvoiceId || undefined,
        notes: resolutionNotes || "Resolved from Explainable AI Drawer"
      });
      await loadDetail(txnId);
      onRefresh();
    } catch (e) {
      console.error("Error saving resolution:", e);
    } finally {
      setIsSaving(false);
    }
  };

  if (!txnId) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-hidden flex justify-end bg-black/70 backdrop-blur-sm animate-fade-in">
      <div className="w-full max-w-2xl h-full bg-slate-950 border-l border-slate-800 flex flex-col shadow-2xl overflow-y-auto">
        {/* Top Header */}
        <div className="p-5 border-b border-slate-800 flex items-center justify-between sticky top-0 bg-slate-950/90 backdrop-blur-md z-10">
          <div className="flex items-center space-x-3">
            <div className="h-9 w-9 rounded-xl bg-cyan-950 border border-cyan-800 flex items-center justify-center">
              <Sparkles className="h-5 w-5 text-cyan-400" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-mono text-base font-bold text-white">{txnId}</span>
                <span className={`px-2 py-0.5 rounded text-[11px] font-bold ${
                  data?.status === "MATCHED"
                    ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
                    : data?.status === "PARTIAL_MATCH"
                    ? "bg-amber-500/20 text-amber-300 border border-amber-500/40"
                    : "bg-rose-500/20 text-rose-300 border border-rose-500/40"
                }`}>
                  {data?.status || "LOADING"}
                </span>
              </div>
              <p className="text-xs text-slate-400">Explainable AI Reconciliation Evidence</p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-2 rounded-lg bg-slate-900 text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Content Body */}
        {isLoading || !data ? (
          <div className="p-12 text-center text-slate-400 flex-1 flex items-center justify-center">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500 mr-2"></div>
            <span>Fetching AI explanation & evidence breakdown...</span>
          </div>
        ) : (
          <div className="p-6 space-y-6 flex-1">
            {/* Confidence Score Gauge Card */}
            <div className="glass-panel p-5 rounded-2xl border border-slate-800/80 bg-gradient-to-r from-slate-900 to-slate-950">
              <div className="flex items-center justify-between">
                <div>
                  <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">AI Confidence Score</span>
                  <div className="text-3xl font-black text-white mt-1">
                    {data.confidence_score.toFixed(1)}%
                  </div>
                </div>
                <div className="text-right">
                  <span className="text-xs text-slate-400 block">Matching Method</span>
                  <span className="text-xs font-mono font-bold text-cyan-400 block mt-1">
                    {data.matching_stage}
                  </span>
                </div>
              </div>

              {/* Progress Bar */}
              <div className="w-full bg-slate-950 rounded-full h-2.5 mt-3 overflow-hidden border border-slate-800">
                <div
                  className={`h-2.5 rounded-full ${
                    data.confidence_score >= 90
                      ? "bg-gradient-to-r from-emerald-500 to-teal-400"
                      : data.confidence_score >= 75
                      ? "bg-gradient-to-r from-amber-500 to-yellow-400"
                      : "bg-gradient-to-r from-rose-500 to-orange-400"
                  }`}
                  style={{ width: `${data.confidence_score}%` }}
                />
              </div>

              {/* Factor breakdown chips */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 mt-4 pt-3 border-t border-slate-800/60 text-xs">
                <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800/80">
                  <span className="text-[10px] text-slate-400 block">Vendor Match</span>
                  <span className="font-bold text-white text-sm">{data.evidence?.vendor_similarity?.toFixed(0) || 0}%</span>
                </div>
                <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800/80">
                  <span className="text-[10px] text-slate-400 block">Amount Variance</span>
                  <span className={`font-bold text-sm ${data.evidence?.amount_difference === 0 ? "text-emerald-400" : "text-amber-400"}`}>
                    ₹{data.evidence?.amount_difference?.toFixed(2) || "0.00"}
                  </span>
                </div>
                <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800/80">
                  <span className="text-[10px] text-slate-400 block">Date Offset</span>
                  <span className="font-bold text-white text-sm">{data.evidence?.days_difference || 0} day(s)</span>
                </div>
                <div className="p-2 rounded-lg bg-slate-950/60 border border-slate-800/80">
                  <span className="text-[10px] text-slate-400 block">Semantic Match</span>
                  <span className="font-bold text-cyan-400 text-sm">{data.evidence?.semantic_similarity?.toFixed(0) || 0}%</span>
                </div>
              </div>
            </div>

            {/* AI Rationale & Recommendation */}
            <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-3">
              <div className="flex items-center space-x-2 text-cyan-400 text-xs font-bold uppercase tracking-wider">
                <Sparkles className="h-4 w-4" />
                <span>AI Financial Rationale</span>
              </div>
              <p className="text-sm text-slate-200 leading-relaxed font-sans">
                {data.ai_reason}
              </p>

              <div className="p-3 rounded-xl bg-slate-900/90 border border-slate-800 mt-2">
                <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">Operational Recommendation</span>
                <p className="text-xs text-cyan-300 font-medium mt-1">
                  👉 {data.ai_recommendation}
                </p>
              </div>
            </div>

            {/* Evidence Checklist */}
            <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-3">
              <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Decision Evidence Factors</h4>
              <div className="space-y-2">
                {data.evidence?.items && data.evidence.items.length > 0 ? (
                  data.evidence.items.map((item: any, idx: number) => (
                    <div key={idx} className="flex items-start space-x-2.5 p-2.5 rounded-lg bg-slate-900/50 border border-slate-800/60 text-xs">
                      {item.passed ? (
                        <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
                      ) : (
                        <AlertTriangle className="h-4 w-4 text-rose-400 shrink-0 mt-0.5" />
                      )}
                      <div>
                        <span className="font-semibold text-white">{item.name}</span>
                        <p className="text-slate-400 mt-0.5">{item.detail}</p>
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="text-xs text-slate-500">No individual factor items recorded.</p>
                )}
              </div>
            </div>

            {/* Three-Way Comparison Cards */}
            <div className="space-y-3">
              <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Three-Way Record Comparison</h4>
              
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {/* 1. Bank Txn Card */}
                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 text-xs space-y-2">
                  <div className="flex items-center space-x-1.5 text-cyan-400 font-bold">
                    <Building2 className="h-3.5 w-3.5" />
                    <span>Bank Statement</span>
                  </div>
                  <div className="text-white font-bold text-sm">
                    {data.bank_transaction ? formatCurrency(data.bank_transaction.amount) : "—"}
                  </div>
                  <div className="text-slate-400">
                    <span className="block font-medium text-slate-300 truncate">{data.bank_transaction?.vendor_name}</span>
                    <span className="block text-[11px]">{data.bank_transaction?.transaction_date}</span>
                    <span className="block text-[10px] text-slate-500 truncate">{data.bank_transaction?.description}</span>
                  </div>
                </div>

                {/* 2. Candidate Invoice Card */}
                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 text-xs space-y-2">
                  <div className="flex items-center space-x-1.5 text-indigo-400 font-bold">
                    <Receipt className="h-3.5 w-3.5" />
                    <span>Candidate Invoice</span>
                  </div>
                  {data.matched_invoice ? (
                    <>
                      <div className="text-white font-bold text-sm">
                        {formatCurrency(data.matched_invoice.amount)}
                      </div>
                      <div className="text-slate-400">
                        <span className="block font-medium text-slate-300 truncate">{data.matched_invoice.vendor_name}</span>
                        <span className="block text-[11px]">{data.matched_invoice.invoice_date}</span>
                        <span className="block text-[10px] text-slate-500 font-mono truncate">{data.matched_invoice.invoice_id}</span>
                      </div>
                    </>
                  ) : (
                    <div className="text-rose-400 font-medium py-3 italic">
                      No AP Invoice Assigned
                    </div>
                  )}
                </div>

                {/* 3. Internal Ledger Card */}
                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 text-xs space-y-2">
                  <div className="flex items-center space-x-1.5 text-purple-400 font-bold">
                    <BookOpen className="h-3.5 w-3.5" />
                    <span>General Ledger</span>
                  </div>
                  {data.matched_ledger ? (
                    <>
                      <div className="text-white font-bold text-sm">
                        {formatCurrency(data.matched_ledger.amount)}
                      </div>
                      <div className="text-slate-400">
                        <span className="block font-medium text-slate-300 truncate">{data.matched_ledger.account}</span>
                        <span className="block text-[11px]">{data.matched_ledger.posting_date}</span>
                        <span className="block text-[10px] text-slate-500 font-mono truncate">{data.matched_ledger.ledger_id}</span>
                      </div>
                    </>
                  ) : (
                    <div className="text-slate-500 py-3 italic">
                      No Ledger Entry Linked
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Manual Candidate Override & Human Actions */}
            <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-4">
              <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Human-in-the-Loop Override</h4>
              
              {/* Select candidate */}
              <div>
                <label className="text-xs text-slate-400 block mb-1">Assign Candidate Invoice:</label>
                <select
                  value={selectedInvoiceId}
                  onChange={(e) => setSelectedInvoiceId(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
                >
                  <option value="">-- No Invoice (Unmatched Exception) --</option>
                  {data.candidate_invoices?.map((ci: any) => (
                    <option key={ci.invoice_id} value={ci.invoice_id}>
                      {ci.invoice_id} — {ci.vendor_name} ({formatCurrency(ci.amount)}) on {ci.invoice_date}
                    </option>
                  ))}
                </select>
              </div>

              {/* Review notes */}
              <div>
                <label className="text-xs text-slate-400 block mb-1">Reviewer Authorization Notes:</label>
                <input
                  type="text"
                  placeholder="e.g. Verified 2% TDS deduction under section 194C / authorized by controller"
                  value={resolutionNotes}
                  onChange={(e) => setResolutionNotes(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
                />
              </div>

              {/* Action Buttons */}
              <div className="flex flex-wrap items-center gap-2 pt-2">
                <button
                  onClick={() => handleAction("APPROVE")}
                  disabled={isSaving}
                  className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold flex items-center space-x-1.5 shadow-md shadow-emerald-600/20 active:scale-95 disabled:opacity-50"
                >
                  <Check className="h-4 w-4" />
                  <span>Approve Match</span>
                </button>

                <button
                  onClick={() => handleAction("OVERRIDE_MATCH")}
                  disabled={isSaving || !selectedInvoiceId}
                  className="px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold flex items-center space-x-1.5 active:scale-95 disabled:opacity-50"
                >
                  <ArrowRight className="h-4 w-4" />
                  <span>Save Override</span>
                </button>

                <button
                  onClick={() => handleAction("MARK_DUPLICATE")}
                  disabled={isSaving}
                  className="px-4 py-2 rounded-xl bg-purple-600 hover:bg-purple-500 text-white text-xs font-bold flex items-center space-x-1.5 active:scale-95 disabled:opacity-50"
                >
                  <Copy className="h-4 w-4" />
                  <span>Flag Duplicate</span>
                </button>

                <button
                  onClick={() => handleAction("REJECT")}
                  disabled={isSaving}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-rose-950 hover:text-rose-300 text-slate-300 text-xs font-bold border border-slate-700 active:scale-95 disabled:opacity-50"
                >
                  <X className="h-4 w-4" />
                  <span>Reject Match</span>
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
