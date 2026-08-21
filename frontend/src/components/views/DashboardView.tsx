import React from "react";
import { 
  CheckCircle2, 
  AlertTriangle, 
  HelpCircle, 
  Copy, 
  Clock, 
  Zap, 
  TrendingUp, 
  ArrowRight, 
  ShieldCheck, 
  FileCheck2,
  DollarSign,
  AlertCircle
} from "lucide-react";
import { 
  PieChart, 
  Pie, 
  Cell, 
  ResponsiveContainer, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  Tooltip, 
  CartesianGrid, 
  Legend 
} from "recharts";
import { ReconciliationSummary, EvaluationMetrics } from "../../types/recon";
import { formatCurrency } from "../../lib/api";

interface DashboardViewProps {
  summary: ReconciliationSummary | null;
  evaluation: EvaluationMetrics | null;
  isRunningDemo: boolean;
  pipelineStep: number;
  onRunDemo: () => void;
  onNavigateTab: (tab: string) => void;
  onOpenExplain: (txnId: string) => void;
}

export const DashboardView: React.FC<DashboardViewProps> = ({
  summary,
  evaluation,
  isRunningDemo,
  pipelineStep,
  onRunDemo,
  onNavigateTab,
  onOpenExplain
}) => {
  if (!summary) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] text-center p-8">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-cyan-500 mb-4"></div>
        <h3 className="text-lg font-semibold text-slate-200">Loading Reconciliation State...</h3>
      </div>
    );
  }

  // Pipeline Step definitions
  const steps = [
    { label: "Generating synthetic records", pct: 15 },
    { label: "Normalizing entities & currencies", pct: 30 },
    { label: "Deterministic rule matching", pct: 50 },
    { label: "Fuzzy string & semantic matching", pct: 70 },
    { label: "LLM reasoning & confidence scoring", pct: 85 },
    { label: "Ground truth evaluation & metrics", pct: 100 }
  ];

  // Pie chart data
  const statusPieData = [
    { name: "Auto Matched", value: summary.matched_count, color: "#10b981" },
    { name: "Partial Match", value: summary.partial_match_count, color: "#f59e0b" },
    { name: "Exceptions", value: summary.exception_count, color: "#f43f5e" },
    { name: "Duplicates", value: summary.duplicate_count, color: "#8b5cf6" },
  ].filter(d => d.value > 0);

  // Category Bar chart data
  const categoryData = Object.entries(summary.category_counts || {}).map(([key, val]) => ({
    name: key.replace(/_/g, " ").replace("TRANSACTION", "").trim(),
    count: val
  }));

  // Vendor risk data
  const vendorRiskData = summary.top_vendors_by_discrepancy || [];

  return (
    <div className="space-y-6">
      {/* Top Banner with Run Demo Trigger */}
      <div className="relative overflow-hidden rounded-2xl glass-panel p-6 border border-slate-800/80 shadow-2xl">
        <div className="absolute top-0 right-0 -mt-12 -mr-12 w-96 h-96 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none" />
        <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 mr-1.5 animate-pulse" />
                Autonomous Engine Active
              </span>
              <span className="text-xs text-slate-400">
                Processed in <strong className="text-slate-200">{summary.processing_time_seconds}s</strong> ({summary.records_per_second} recs/sec)
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight mt-1.5">
              Financial Reconciliation Controller
            </h1>
            <p className="text-sm text-slate-300 max-w-2xl mt-1">
              Multi-stage automated matching across Bank Statements, AP Invoices, and General Ledger. Closes the finance-operations loop with measured accuracy and explainable evidence.
            </p>
          </div>

          <div className="flex items-center space-x-3 shrink-0">
            <button
              onClick={() => onNavigateTab("controller")}
              className="px-4 py-2.5 rounded-xl text-sm font-medium bg-slate-900/90 border border-slate-700 text-slate-200 hover:text-white hover:bg-slate-800 transition-all flex items-center space-x-2"
            >
              <span>Ask Finance Controller</span>
              <ArrowRight className="h-4 w-4 text-cyan-400" />
            </button>
            <button
              onClick={onRunDemo}
              disabled={isRunningDemo}
              className="px-5 py-2.5 rounded-xl text-sm font-bold bg-gradient-to-r from-cyan-500 via-blue-600 to-indigo-600 hover:from-cyan-400 hover:to-blue-500 text-white shadow-lg shadow-cyan-500/25 transition-all flex items-center space-x-2 active:scale-95 disabled:opacity-50"
            >
              <Zap className="h-4 w-4 fill-current" />
              <span>{isRunningDemo ? "Processing Pipeline..." : "Run 100-Record Demo"}</span>
            </button>
          </div>
        </div>

        {/* Live Pipeline Progress Indicator */}
        {isRunningDemo && (
          <div className="mt-6 pt-5 border-t border-slate-800/80">
            <div className="flex items-center justify-between text-xs mb-2">
              <span className="text-cyan-400 font-semibold flex items-center space-x-1.5">
                <span className="animate-spin inline-block h-3 w-3 border-2 border-cyan-400 border-t-transparent rounded-full" />
                <span>{steps[Math.min(pipelineStep, steps.length - 1)].label}...</span>
              </span>
              <span className="text-slate-400 font-mono">{steps[Math.min(pipelineStep, steps.length - 1)].pct}%</span>
            </div>
            <div className="w-full bg-slate-900 rounded-full h-2 overflow-hidden">
              <div 
                className="bg-gradient-to-r from-cyan-500 to-emerald-400 h-2 rounded-full transition-all duration-300"
                style={{ width: `${steps[Math.min(pipelineStep, steps.length - 1)].pct}%` }}
              />
            </div>
          </div>
        )}
      </div>

      {/* KPI Cards Row */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3.5">
        {/* Match Rate */}
        <div className="glass-card p-4 rounded-xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Match Rate</span>
            <TrendingUp className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-white">{summary.match_rate}%</div>
            <p className="text-[11px] text-emerald-400 font-medium mt-0.5">
              {summary.matched_count + summary.partial_match_count}/{summary.total_records} Resolved
            </p>
          </div>
        </div>

        {/* Auto Matched */}
        <div className="glass-card p-4 rounded-xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Auto Reconciled</span>
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-emerald-400">{summary.matched_count}</div>
            <p className="text-[11px] text-slate-400 mt-0.5">
              {summary.auto_match_rate}% auto-closed
            </p>
          </div>
        </div>

        {/* Partial Matches */}
        <div className="glass-card p-4 rounded-xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Partial Matches</span>
            <AlertTriangle className="h-4 w-4 text-amber-400" />
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-amber-400">{summary.partial_match_count}</div>
            <p className="text-[11px] text-slate-400 mt-0.5">
              Tolerance discrepancies
            </p>
          </div>
        </div>

        {/* Exceptions & Unmatched */}
        <div className="glass-card p-4 rounded-xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Exceptions</span>
            <AlertCircle className="h-4 w-4 text-rose-400" />
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-rose-400">{summary.exception_count + summary.duplicate_count}</div>
            <p className="text-[11px] text-rose-400/80 mt-0.5">
              Requires review
            </p>
          </div>
        </div>

        {/* Average Confidence */}
        <div className="glass-card p-4 rounded-xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Avg Confidence</span>
            <ShieldCheck className="h-4 w-4 text-cyan-400" />
          </div>
          <div className="mt-2">
            <div className="text-2xl font-black text-cyan-400">{summary.average_confidence}%</div>
            <p className="text-[11px] text-slate-400 mt-0.5">
              Multi-factor composite
            </p>
          </div>
        </div>

        {/* Total Capital */}
        <div className="glass-card p-4 rounded-xl border border-slate-800 flex flex-col justify-between">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Reconciled Capital</span>
            <DollarSign className="h-4 w-4 text-sky-400" />
          </div>
          <div className="mt-2">
            <div className="text-lg font-black text-white truncate">
              {formatCurrency(summary.total_reconciled_value)}
            </div>
            <p className="text-[11px] text-rose-400 font-medium truncate mt-0.5">
              {formatCurrency(summary.total_unresolved_value)} pending
            </p>
          </div>
        </div>
      </div>

      {/* Main Charts & Breakdown Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Donut Chart: Status Breakdown */}
        <div className="glass-panel p-5 rounded-2xl border border-slate-800/80">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-white">Reconciliation Breakdown</h2>
            <span className="text-xs text-slate-400">{summary.total_records} Total Records</span>
          </div>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={statusPieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={55}
                  outerRadius={85}
                  paddingAngle={4}
                  dataKey="value"
                >
                  {statusPieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "8px", color: "#fff" }}
                  itemStyle={{ color: "#fff" }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>

          {/* Legend row */}
          <div className="grid grid-cols-2 gap-2 mt-2 pt-3 border-t border-slate-800 text-xs">
            {statusPieData.map((item) => (
              <div key={item.name} className="flex items-center justify-between px-2 py-1 rounded bg-slate-900/60">
                <div className="flex items-center space-x-2">
                  <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: item.color }} />
                  <span className="text-slate-300 font-medium">{item.name}</span>
                </div>
                <span className="font-bold text-white">{item.value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Bar Chart: Exception Root Causes */}
        <div className="glass-panel p-5 rounded-2xl border border-slate-800/80">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-white">Exception Root Causes</h2>
            <button 
              onClick={() => onNavigateTab("exceptions")}
              className="text-xs text-cyan-400 hover:text-cyan-300 font-medium flex items-center space-x-1"
            >
              <span>View Queue</span>
              <ArrowRight className="h-3 w-3" />
            </button>
          </div>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={categoryData} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis 
                  dataKey="name" 
                  tick={{ fill: "#94a3b8", fontSize: 10 }} 
                  interval={0}
                  angle={-20}
                  textAnchor="end"
                />
                <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} />
                <Tooltip 
                  contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "8px" }}
                />
                <Bar dataKey="count" fill="#f43f5e" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="mt-2 text-xs text-slate-400 text-center">
            Top exception driver: <strong className="text-slate-200">Amount Mismatch (TDS/Fee Deductions)</strong>
          </div>
        </div>

        {/* Top Vendor Discrepancy Risk */}
        <div className="glass-panel p-5 rounded-2xl border border-slate-800/80 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-base font-bold text-white">Top Vendor Discrepancy Exposure</h2>
              <span className="text-[11px] text-slate-400">By Unresolved Amount</span>
            </div>

            <div className="space-y-3 mt-4">
              {vendorRiskData.map((v, idx) => (
                <div key={v.vendor} className="p-2.5 rounded-xl bg-slate-900/70 border border-slate-800/80">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-white truncate max-w-[180px]">{v.vendor}</span>
                    <span className="text-rose-400 font-bold">{formatCurrency(v.amount)}</span>
                  </div>
                  <div className="flex items-center justify-between text-[11px] text-slate-400 mt-1">
                    <span>{v.count} discrepancies</span>
                    <span className="text-slate-500 font-mono">Rank #{idx+1}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button
            onClick={() => onNavigateTab("controller")}
            className="w-full mt-4 py-2.5 px-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-cyan-300 transition-colors flex items-center justify-center space-x-1.5"
          >
            <span>Analyze Vendor Risk with Controller AI</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>

      {/* Measured Accuracy Callout */}
      {evaluation && (
        <div className="glass-panel p-5 rounded-2xl border border-slate-800/80 bg-gradient-to-r from-slate-950 via-slate-900 to-slate-950">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div>
              <div className="flex items-center space-x-2">
                <FileCheck2 className="h-5 w-5 text-cyan-400" />
                <h3 className="text-base font-bold text-white">Measured Evaluation Metrics (Ground-Truth Validated)</h3>
              </div>
              <p className="text-xs text-slate-400 mt-1">
                ReconAI computes strict statistical Precision, Recall, and F1 scores against synthetic ground-truth mappings.
              </p>
            </div>

            <div className="flex items-center space-x-6 shrink-0">
              <div className="text-center">
                <div className="text-xl font-extrabold text-cyan-400">{evaluation.precision}%</div>
                <div className="text-[11px] text-slate-400 uppercase tracking-wider">Precision</div>
              </div>
              <div className="text-center">
                <div className="text-xl font-extrabold text-emerald-400">{evaluation.recall}%</div>
                <div className="text-[11px] text-slate-400 uppercase tracking-wider">Recall</div>
              </div>
              <div className="text-center">
                <div className="text-xl font-extrabold text-blue-400">{evaluation.f1_score}%</div>
                <div className="text-[11px] text-slate-400 uppercase tracking-wider">F1 Score</div>
              </div>
              <button
                onClick={() => onNavigateTab("evaluation")}
                className="px-3.5 py-2 rounded-lg bg-cyan-950/80 text-cyan-300 border border-cyan-800/60 text-xs font-semibold hover:bg-cyan-900 transition-colors"
              >
                Full Evaluation
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
