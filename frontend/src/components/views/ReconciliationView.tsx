import React, { useState, useEffect } from "react";
import { 
  Search, 
  Filter, 
  ChevronRight, 
  CheckCircle2, 
  AlertTriangle, 
  AlertCircle, 
  Copy, 
  Sparkles,
  Info,
  ArrowUpDown
} from "lucide-react";
import { ReconciliationResult, MatchStatus } from "../../types/recon";
import { fetchResults, formatCurrency } from "../../lib/api";

interface ReconciliationViewProps {
  onOpenExplain: (txnId: string) => void;
}

export const ReconciliationView: React.FC<ReconciliationViewProps> = ({ onOpenExplain }) => {
  const [results, setResults] = useState<ReconciliationResult[]>([]);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [search, setSearch] = useState<string>("");
  const [statusFilter, setStatusFilter] = useState<string>("ALL");
  const [severityFilter, setSeverityFilter] = useState<string>("ALL");
  const [stageFilter, setStageFilter] = useState<string>("ALL");

  useEffect(() => {
    loadData();
  }, [search, statusFilter, severityFilter, stageFilter]);

  const loadData = async () => {
    setIsLoading(true);
    try {
      const data = await fetchResults({
        search: search || undefined,
        status: statusFilter !== "ALL" ? statusFilter : undefined,
        severity: severityFilter !== "ALL" ? severityFilter : undefined,
        stage: stageFilter !== "ALL" ? stageFilter : undefined,
        limit: 150
      });
      setResults(data.items);
      setTotalCount(data.total);
    } catch (e) {
      console.error("Error loading reconciliation results:", e);
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusBadge = (status: MatchStatus) => {
    switch (status) {
      case "MATCHED":
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
            <CheckCircle2 className="h-3 w-3 mr-1" />
            MATCHED
          </span>
        );
      case "PARTIAL_MATCH":
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30">
            <AlertTriangle className="h-3 w-3 mr-1" />
            PARTIAL MATCH
          </span>
        );
      case "DUPLICATE":
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-purple-500/15 text-purple-300 border border-purple-500/30">
            <Copy className="h-3 w-3 mr-1" />
            DUPLICATE
          </span>
        );
      case "EXCEPTION":
      default:
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-500/15 text-rose-300 border border-rose-500/30">
            <AlertCircle className="h-3 w-3 mr-1" />
            EXCEPTION
          </span>
        );
    }
  };

  const getStageBadge = (stage: string) => {
    if (stage.includes("DETERMINISTIC")) return <span className="text-[11px] text-blue-400 font-mono">Stage 2: Deterministic</span>;
    if (stage.includes("FUZZY")) return <span className="text-[11px] text-indigo-400 font-mono">Stage 3: Fuzzy</span>;
    if (stage.includes("SEMANTIC")) return <span className="text-[11px] text-purple-400 font-mono">Stage 4: Semantic</span>;
    if (stage.includes("LLM")) return <span className="text-[11px] text-cyan-400 font-mono flex items-center gap-1"><Sparkles className="h-2.5 w-2.5" />Stage 5: LLM Reasoning</span>;
    if (stage.includes("OVERRIDE")) return <span className="text-[11px] text-emerald-400 font-mono">Human Override</span>;
    return <span className="text-[11px] text-slate-400 font-mono">{stage}</span>;
  };

  return (
    <div className="space-y-4">
      {/* Header with Search and Multifaceted Filters */}
      <div className="glass-panel p-4 rounded-2xl border border-slate-800/80 space-y-3">
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
          {/* Search Box */}
          <div className="relative flex-1">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
            <input
              type="text"
              placeholder="Search by Transaction ID, Invoice ID, Vendor, Reference, or Description..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 bg-slate-900 border border-slate-800 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 transition-colors"
            />
          </div>

          {/* Records Counter */}
          <div className="text-xs text-slate-400 shrink-0 self-center">
            Showing <strong className="text-white">{results.length}</strong> of <strong className="text-white">{totalCount}</strong> records
          </div>
        </div>

        {/* Filter Pills */}
        <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-800/50">
          <div className="flex items-center space-x-1 text-xs text-slate-400 mr-2">
            <Filter className="h-3.5 w-3.5" />
            <span>Filters:</span>
          </div>

          {/* Status Filter */}
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Statuses</option>
            <option value="MATCHED">Matched</option>
            <option value="PARTIAL_MATCH">Partial Match</option>
            <option value="EXCEPTION">Exception</option>
            <option value="DUPLICATE">Duplicate</option>
          </select>

          {/* Severity Filter */}
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Severities</option>
            <option value="CRITICAL">Critical</option>
            <option value="HIGH">High</option>
            <option value="MEDIUM">Medium</option>
            <option value="LOW">Low</option>
          </select>

          {/* Stage Filter */}
          <select
            value={stageFilter}
            onChange={(e) => setStageFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Matching Stages</option>
            <option value="STAGE_2_DETERMINISTIC">Stage 2: Deterministic</option>
            <option value="STAGE_3_FUZZY">Stage 3: Fuzzy</option>
            <option value="STAGE_5_LLM_REASONING">Stage 5: LLM Reasoning</option>
            <option value="HUMAN_OVERRIDE">Human Override</option>
          </select>

          {(statusFilter !== "ALL" || severityFilter !== "ALL" || stageFilter !== "ALL" || search) && (
            <button
              onClick={() => {
                setStatusFilter("ALL");
                setSeverityFilter("ALL");
                setStageFilter("ALL");
                setSearch("");
              }}
              className="text-xs text-cyan-400 hover:text-cyan-300 font-medium ml-auto"
            >
              Reset Filters
            </button>
          )}
        </div>
      </div>

      {/* Main Data Table */}
      <div className="glass-panel rounded-2xl border border-slate-800/80 overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-900/80 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                <th className="py-3.5 px-4">Transaction</th>
                <th className="py-3.5 px-4">Date</th>
                <th className="py-3.5 px-4">Vendor & Narrative</th>
                <th className="py-3.5 px-4">Bank Amount</th>
                <th className="py-3.5 px-4">Matched Invoice</th>
                <th className="py-3.5 px-4">Confidence</th>
                <th className="py-3.5 px-4">Status</th>
                <th className="py-3.5 px-4">Matching Method</th>
                <th className="py-3.5 px-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-xs">
              {isLoading ? (
                <tr>
                  <td colSpan={9} className="py-12 text-center text-slate-400">
                    <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500 mb-2"></div>
                    <p>Loading reconciliation records...</p>
                  </td>
                </tr>
              ) : results.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-12 text-center text-slate-400">
                    No transactions match your active filters. Try adjusting search or filters.
                  </td>
                </tr>
              ) : (
                results.map((row) => {
                  const txn = row.bank_transaction;
                  const inv = row.matched_invoice;
                  const conf = row.confidence_score;
                  
                  return (
                    <tr
                      key={row.transaction_id}
                      onClick={() => onOpenExplain(row.transaction_id)}
                      className="hover:bg-slate-800/50 cursor-pointer transition-colors group"
                    >
                      {/* Txn ID */}
                      <td className="py-3 px-4 font-mono font-bold text-cyan-400 group-hover:text-cyan-300">
                        {row.transaction_id}
                      </td>

                      {/* Date */}
                      <td className="py-3 px-4 text-slate-300 whitespace-nowrap">
                        {txn?.transaction_date || "—"}
                      </td>

                      {/* Vendor & Narrative */}
                      <td className="py-3 px-4 max-w-xs">
                        <div className="font-semibold text-white truncate">{txn?.vendor_name || "Unknown"}</div>
                        <div className="text-[11px] text-slate-400 truncate">{txn?.description || "—"}</div>
                      </td>

                      {/* Bank Amount */}
                      <td className="py-3 px-4 font-bold text-white whitespace-nowrap">
                        {txn ? formatCurrency(txn.amount) : "—"}
                      </td>

                      {/* Matched Invoice */}
                      <td className="py-3 px-4">
                        {row.invoice_id ? (
                          <div>
                            <span className="font-mono text-cyan-300 font-medium">{row.invoice_id}</span>
                            {inv && (
                              <span className="text-[11px] text-slate-400 block truncate">
                                {formatCurrency(inv.amount)}
                              </span>
                            )}
                          </div>
                        ) : (
                          <span className="text-slate-500 italic">None</span>
                        )}
                      </td>

                      {/* Confidence Gauge */}
                      <td className="py-3 px-4 whitespace-nowrap">
                        <div className="flex items-center space-x-2">
                          <div className="w-12 bg-slate-900 rounded-full h-1.5 overflow-hidden">
                            <div
                              className={`h-1.5 rounded-full ${
                                conf >= 90 ? "bg-emerald-400" : conf >= 75 ? "bg-amber-400" : "bg-rose-400"
                              }`}
                              style={{ width: `${conf}%` }}
                            />
                          </div>
                          <span className="font-mono font-semibold text-slate-200">{conf.toFixed(0)}%</span>
                        </div>
                      </td>

                      {/* Status Badge */}
                      <td className="py-3 px-4 whitespace-nowrap">
                        {getStatusBadge(row.status)}
                      </td>

                      {/* Matching Method */}
                      <td className="py-3 px-4 whitespace-nowrap">
                        {getStageBadge(row.matching_stage)}
                      </td>

                      {/* Action Chevron */}
                      <td className="py-3 px-4 text-right">
                        <span className="inline-flex items-center text-slate-400 group-hover:text-cyan-400 transition-colors">
                          <span className="text-[11px] mr-1 hidden sm:inline">Inspect</span>
                          <ChevronRight className="h-4 w-4" />
                        </span>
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
