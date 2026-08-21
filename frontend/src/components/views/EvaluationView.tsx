import React, { useState, useEffect } from "react";
import { 
  CheckCircle2, 
  Target, 
  BarChart2, 
  Clock, 
  Zap, 
  ShieldCheck, 
  HelpCircle,
  FileCheck2,
  TrendingUp,
  AlertCircle
} from "lucide-react";
import { EvaluationMetrics } from "../../types/recon";
import { fetchEvaluation, formatCurrency } from "../../lib/api";

export const EvaluationView: React.FC = () => {
  const [evalData, setEvalData] = useState<EvaluationMetrics | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    loadEvaluation();
  }, []);

  const loadEvaluation = async () => {
    setIsLoading(true);
    try {
      const data = await fetchEvaluation();
      setEvalData(data);
    } catch (e) {
      console.error("Error loading evaluation metrics:", e);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading || !evalData) {
    return (
      <div className="p-12 text-center text-slate-400 glass-panel rounded-2xl">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500 mb-2"></div>
        <p>Calculating ground-truth evaluation metrics...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800/80">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <FileCheck2 className="h-6 w-6 text-cyan-400" />
              <h1 className="text-xl font-bold text-white">Reconciliation Accuracy & Evaluation</h1>
            </div>
            <p className="text-xs text-slate-400 mt-1">
              Statistical benchmark evaluated against ground-truth labels across the entire batch dataset.
            </p>
          </div>

          <div className="px-3.5 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-xs font-mono text-cyan-400 flex items-center space-x-2">
            <Clock className="h-3.5 w-3.5" />
            <span>Throughput: {evalData.throughput_records_per_sec} recs/sec</span>
          </div>
        </div>
      </div>

      {/* Main 4 Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Precision */}
        <div className="glass-card p-5 rounded-2xl border border-slate-800/80">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Precision</span>
            <Target className="h-4 w-4 text-cyan-400" />
          </div>
          <div className="text-3xl font-black text-white mt-2">
            {evalData.precision}%
          </div>
          <p className="text-[11px] text-cyan-400 mt-1">
            TP / (TP + FP) — Correctness of matches
          </p>
          <div className="w-full bg-slate-950 rounded-full h-1.5 mt-3 overflow-hidden">
            <div className="bg-cyan-400 h-1.5 rounded-full" style={{ width: `${evalData.precision}%` }} />
          </div>
        </div>

        {/* Recall */}
        <div className="glass-card p-5 rounded-2xl border border-slate-800/80">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Recall</span>
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="text-3xl font-black text-emerald-400 mt-2">
            {evalData.recall}%
          </div>
          <p className="text-[11px] text-emerald-400 mt-1">
            TP / (TP + FN) — Coverage of valid records
          </p>
          <div className="w-full bg-slate-950 rounded-full h-1.5 mt-3 overflow-hidden">
            <div className="bg-emerald-400 h-1.5 rounded-full" style={{ width: `${evalData.recall}%` }} />
          </div>
        </div>

        {/* F1 Score */}
        <div className="glass-card p-5 rounded-2xl border border-slate-800/80">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>F1 Score</span>
            <ShieldCheck className="h-4 w-4 text-indigo-400" />
          </div>
          <div className="text-3xl font-black text-indigo-400 mt-2">
            {evalData.f1_score}%
          </div>
          <p className="text-[11px] text-indigo-400 mt-1">
            Harmonic mean of precision & recall
          </p>
          <div className="w-full bg-slate-950 rounded-full h-1.5 mt-3 overflow-hidden">
            <div className="bg-indigo-400 h-1.5 rounded-full" style={{ width: `${evalData.f1_score}%` }} />
          </div>
        </div>

        {/* Match Rate */}
        <div className="glass-card p-5 rounded-2xl border border-slate-800/80">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Match Rate</span>
            <TrendingUp className="h-4 w-4 text-amber-400" />
          </div>
          <div className="text-3xl font-black text-amber-400 mt-2">
            {evalData.match_rate}%
          </div>
          <p className="text-[11px] text-amber-400 mt-1">
            (Matched + Valid Partial) / Total
          </p>
          <div className="w-full bg-slate-950 rounded-full h-1.5 mt-3 overflow-hidden">
            <div className="bg-amber-400 h-1.5 rounded-full" style={{ width: `${evalData.match_rate}%` }} />
          </div>
        </div>
      </div>

      {/* Confusion Matrix & Error Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Confusion Matrix Table */}
        <div className="glass-panel p-5 rounded-2xl border border-slate-800/80">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-white">Reconciliation Confusion Matrix</h3>
            <span className="text-xs text-slate-400">{evalData.total_records} Total Records</span>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            {/* True Positives */}
            <div className="p-4 rounded-xl bg-emerald-950/30 border border-emerald-500/40">
              <span className="text-[10px] text-emerald-400 uppercase font-bold tracking-wider block">True Positives (TP)</span>
              <div className="text-2xl font-black text-white mt-1">{evalData.true_positives}</div>
              <p className="text-[11px] text-slate-300 mt-1">Correctly matched transactions with expected invoice.</p>
            </div>

            {/* False Positives */}
            <div className="p-4 rounded-xl bg-rose-950/30 border border-rose-500/40">
              <span className="text-[10px] text-rose-400 uppercase font-bold tracking-wider block">False Positives (FP)</span>
              <div className="text-2xl font-black text-white mt-1">{evalData.false_positives}</div>
              <p className="text-[11px] text-slate-300 mt-1">Matched to incorrect invoice or matched unmatched record.</p>
            </div>

            {/* False Negatives */}
            <div className="p-4 rounded-xl bg-amber-950/30 border border-amber-500/40">
              <span className="text-[10px] text-amber-400 uppercase font-bold tracking-wider block">False Negatives (FN)</span>
              <div className="text-2xl font-black text-white mt-1">{evalData.false_negatives}</div>
              <p className="text-[11px] text-slate-300 mt-1">Valid match existed but engine flagged as exception.</p>
            </div>

            {/* True Negatives */}
            <div className="p-4 rounded-xl bg-cyan-950/30 border border-cyan-500/40">
              <span className="text-[10px] text-cyan-400 uppercase font-bold tracking-wider block">Correctly Unmatched (TN)</span>
              <div className="text-2xl font-black text-white mt-1">{evalData.true_negatives}</div>
              <p className="text-[11px] text-slate-300 mt-1">Correctly identified unbilled / duplicate transactions.</p>
            </div>
          </div>
        </div>

        {/* Methodology & Buildathon Rigor Card */}
        <div className="glass-panel p-5 rounded-2xl border border-slate-800/80 flex flex-col justify-between">
          <div>
            <h3 className="text-base font-bold text-white mb-2">Evaluation Methodology</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Unlike generic chatbot demos, ReconAI evaluates its reconciliation performance against <strong>synthetic ground-truth mappings</strong> generated with deterministic seeds.
            </p>

            <div className="space-y-2.5 mt-4 text-xs text-slate-300">
              <div className="flex items-start space-x-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
                <span><strong>No Cherry-Picking:</strong> Metrics reflect all records in the batch including messy edge cases.</span>
              </div>
              <div className="flex items-start space-x-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
                <span><strong>Injected Discrepancies:</strong> 12% fuzzy names, 8% amount variances, 5% date lags, 4% duplicate debits.</span>
              </div>
              <div className="flex items-start space-x-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
                <span><strong>Conservative Automation:</strong> When confidence is below threshold, ReconAI raises an exception rather than guessing.</span>
              </div>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-slate-900 border border-slate-800 text-[11px] text-slate-400 mt-4">
            <strong className="text-slate-200">Core Principle:</strong> Knowing when <em>not</em> to automate is an essential component of autonomous finance controllership.
          </div>
        </div>
      </div>
    </div>
  );
};
