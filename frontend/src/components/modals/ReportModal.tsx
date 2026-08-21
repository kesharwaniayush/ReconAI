import React, { useState } from "react";
import { X, Download, FileText, CheckCircle2, ShieldCheck } from "lucide-react";
import { ReconciliationSummary, EvaluationMetrics } from "../../types/recon";
import { formatCurrency } from "../../lib/api";

interface ReportModalProps {
  isOpen: boolean;
  onClose: () => void;
  summary: ReconciliationSummary | null;
  evaluation: EvaluationMetrics | null;
}

export const ReportModal: React.FC<ReportModalProps> = ({
  isOpen,
  onClose,
  summary,
  evaluation
}) => {
  const [downloadFormat, setDownloadFormat] = useState<"markdown" | "json">("markdown");

  if (!isOpen || !summary) return null;

  const handleDownload = () => {
    const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api";
    window.open(`${API_BASE}/report/download?format=${downloadFormat}`, "_blank");
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-fade-in">
      <div className="w-full max-w-2xl bg-slate-950 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden glass-panel flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="p-5 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center space-x-2.5">
            <div className="p-2 rounded-xl bg-cyan-950 border border-cyan-800 text-cyan-400">
              <FileText className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-white">Reconciliation Audit Report</h2>
              <p className="text-xs text-slate-400">Certified Executive Finance Operations Summary</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Report Preview */}
        <div className="p-6 space-y-4 text-xs overflow-y-auto flex-1 font-mono bg-slate-950/80">
          <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-3">
            <div className="border-b border-slate-800 pb-2">
              <span className="text-cyan-400 font-bold text-sm"># ReconAI — Financial Reconciliation Executive Report</span>
              <p className="text-[11px] text-slate-500 mt-0.5">Generated: {new Date().toUTCString()}</p>
            </div>

            <div className="space-y-1 text-slate-300">
              <p className="text-white font-bold text-xs uppercase tracking-wider text-cyan-300">## 1. Executive KPIs</p>
              <p>• Total Records: <strong className="text-white">{summary.total_records}</strong></p>
              <p>• Processing Time: <strong className="text-white">{summary.processing_time_seconds}s</strong> ({summary.records_per_second} recs/sec)</p>
              <p>• Overall Match Rate: <strong className="text-emerald-400">{summary.match_rate}%</strong></p>
              <p>• Auto Reconciled: <strong className="text-white">{summary.matched_count}</strong> ({summary.auto_match_rate}%)</p>
              <p>• Partial Matches (Triage): <strong className="text-amber-400">{summary.partial_match_count}</strong></p>
              <p>• Unresolved Exceptions: <strong className="text-rose-400">{summary.exception_count}</strong></p>
              <p>• Flagged Duplicates: <strong className="text-purple-400">{summary.duplicate_count}</strong></p>
            </div>

            <div className="space-y-1 text-slate-300 pt-2 border-t border-slate-800">
              <p className="text-white font-bold text-xs uppercase tracking-wider text-cyan-300">## 2. Capital Balances</p>
              <p>• Total Capital Processed: <strong className="text-white">{formatCurrency(summary.total_transaction_value)}</strong></p>
              <p>• Reconciled Capital: <strong className="text-emerald-400">{formatCurrency(summary.total_reconciled_value)}</strong></p>
              <p>• Unresolved Capital: <strong className="text-rose-400">{formatCurrency(summary.total_unresolved_value)}</strong></p>
            </div>

            {evaluation && (
              <div className="space-y-1 text-slate-300 pt-2 border-t border-slate-800">
                <p className="text-white font-bold text-xs uppercase tracking-wider text-cyan-300">## 3. Measured Statistical Accuracy</p>
                <p>• Precision: <strong className="text-cyan-400">{evaluation.precision}%</strong></p>
                <p>• Recall: <strong className="text-emerald-400">{evaluation.recall}%</strong></p>
                <p>• F1 Score: <strong className="text-indigo-400">{evaluation.f1_score}%</strong></p>
                <p>• Average Confidence: <strong className="text-slate-200">{summary.average_confidence}%</strong></p>
              </div>
            )}
          </div>
        </div>

        {/* Footer Actions */}
        <div className="p-4 border-t border-slate-800 flex items-center justify-between bg-slate-950">
          <div className="flex items-center space-x-2 text-xs">
            <span className="text-slate-400">Format:</span>
            <button
              onClick={() => setDownloadFormat("markdown")}
              className={`px-2.5 py-1 rounded-lg transition-colors ${
                downloadFormat === "markdown" ? "bg-cyan-600 text-white font-bold" : "bg-slate-900 text-slate-400"
              }`}
            >
              Markdown (.md)
            </button>
            <button
              onClick={() => setDownloadFormat("json")}
              className={`px-2.5 py-1 rounded-lg transition-colors ${
                downloadFormat === "json" ? "bg-cyan-600 text-white font-bold" : "bg-slate-900 text-slate-400"
              }`}
            >
              JSON (.json)
            </button>
          </div>

          <div className="flex items-center space-x-2">
            <button
              onClick={onClose}
              className="px-3.5 py-2 rounded-xl bg-slate-900 text-slate-300 hover:text-white text-xs"
            >
              Close
            </button>
            <button
              onClick={handleDownload}
              className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white text-xs font-bold shadow-md shadow-cyan-500/20 flex items-center space-x-1.5 active:scale-95"
            >
              <Download className="h-4 w-4" />
              <span>Download Report</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
