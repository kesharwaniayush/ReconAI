import React, { useState } from "react";
import { 
  Play, 
  Upload, 
  ChevronDown, 
  RefreshCw, 
  Calendar, 
  ShieldCheck, 
  User,
  Sliders
} from "lucide-react";

interface HeaderProps {
  activeTab: string;
  onRunDemo: (count?: number) => void;
  onOpenUpload: () => void;
  isRunningDemo: boolean;
  recordCount: number;
  setRecordCount: (count: number) => void;
}

export const Header: React.FC<HeaderProps> = ({
  activeTab,
  onRunDemo,
  onOpenUpload,
  isRunningDemo,
  recordCount,
  setRecordCount
}) => {
  const [dateRange, setDateRange] = useState<string>("Last 7 Days");
  const [showDateDropdown, setShowDateDropdown] = useState<boolean>(false);
  const [showCountDropdown, setShowCountDropdown] = useState<boolean>(false);

  const getPageMeta = () => {
    switch (activeTab) {
      case "reconciliation":
        return { title: "Reconciliation", subtitle: "Complete table of bank, invoice, and ledger records" };
      case "exceptions":
        return { title: "Exceptions Queue", subtitle: "Triage and resolve ambiguous financial discrepancies" };
      case "evaluation":
        return { title: "Evaluation & Accuracy", subtitle: "Measured precision, recall, and F1 benchmarks against ground truth" };
      case "audit":
        return { title: "Audit Trail", subtitle: "Immutable chronological history of all automated and human actions" };
      case "controller":
        return { title: "Finance Controller AI", subtitle: "Grounded conversational assistant with direct database calculations" };
      case "reports":
        return { title: "Reports & Documentation", subtitle: "Executive reconciliation audit reports and API exports" };
      case "settings":
        return { title: "Settings & Policies", subtitle: "Configure matching thresholds, amount tolerances, and AI reasoning" };
      case "dashboard":
      default:
        return { title: "Dashboard", subtitle: "Real-time reconciliation overview and key metrics" };
    }
  };

  const meta = getPageMeta();

  return (
    <header className="h-20 px-6 border-b border-[#212822] bg-[#0d110e] flex items-center justify-between gap-4 sticky top-0 z-30">
      {/* Left: Page Title & Subtitle */}
      <div>
        <h1 className="text-xl font-bold text-[#f1f5f0] tracking-tight">{meta.title}</h1>
        <p className="text-xs text-[#8b9489] mt-0.5">{meta.subtitle}</p>
      </div>

      {/* Right: Controls & User Profile */}
      <div className="flex items-center space-x-3 shrink-0">
        
        {/* Date Filter Dropdown */}
        <div className="relative hidden md:block">
          <button
            onClick={() => setShowDateDropdown(!showDateDropdown)}
            className="flex items-center space-x-2 px-3.5 py-2 rounded-xl bg-[#131713] border border-[#212822] hover:border-[#2d3a2e] text-xs font-medium text-[#f1f5f0] transition-colors"
          >
            <span>{dateRange}</span>
            <ChevronDown className="h-3.5 w-3.5 text-[#8b9489]" />
          </button>

          {showDateDropdown && (
            <div className="absolute right-0 mt-1.5 w-36 rounded-xl bg-[#131713] border border-[#212822] shadow-2xl p-1 z-50 animate-fade-in">
              {["Last 7 Days", "Last 30 Days", "Last Quarter", "All Time"].map((d) => (
                <button
                  key={d}
                  onClick={() => {
                    setDateRange(d);
                    setShowDateDropdown(false);
                  }}
                  className={`w-full text-left px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                    dateRange === d
                      ? "bg-[#182219] text-[#e5b842] font-semibold"
                      : "text-[#9aa599] hover:bg-[#1c221d] hover:text-white"
                  }`}
                >
                  {d}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Dataset Size Selector */}
        <div className="relative">
          <button
            onClick={() => setShowCountDropdown(!showCountDropdown)}
            className="flex items-center space-x-1.5 px-3 py-2 rounded-xl bg-[#131713] border border-[#212822] hover:border-[#2d3a2e] text-xs font-medium text-[#f1f5f0] transition-colors"
            title="Batch Record Count"
          >
            <span className="text-[#e5b842] font-bold">{recordCount}</span>
            <span className="text-[#8b9489]">recs</span>
            <ChevronDown className="h-3 w-3 text-[#8b9489]" />
          </button>

          {showCountDropdown && (
            <div className="absolute right-0 mt-1.5 w-32 rounded-xl bg-[#131713] border border-[#212822] shadow-2xl p-1 z-50 animate-fade-in">
              {[50, 100, 250, 500].map((count) => (
                <button
                  key={count}
                  onClick={() => {
                    setRecordCount(count);
                    setShowCountDropdown(false);
                  }}
                  className={`w-full text-left px-3 py-1.5 rounded-lg text-xs font-medium transition-colors flex items-center justify-between ${
                    recordCount === count
                      ? "bg-[#182219] text-[#e5b842] font-bold"
                      : "text-[#9aa599] hover:bg-[#1c221d] hover:text-white"
                  }`}
                >
                  <span>{count} records</span>
                  {recordCount === count && <span className="text-[#e5b842] text-xs">✓</span>}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Green Button: Run Demo */}
        <button
          onClick={() => onRunDemo(recordCount)}
          disabled={isRunningDemo}
          className="flex items-center space-x-2 px-4 py-2 rounded-xl text-xs font-bold bg-[#1e3421] hover:bg-[#254229] border border-[#345c38] text-[#4ade80] shadow-lg shadow-green-950/40 transition-all active:scale-95 disabled:opacity-50"
        >
          {isRunningDemo ? (
            <>
              <RefreshCw className="h-4 w-4 animate-spin" />
              <span>Running...</span>
            </>
          ) : (
            <>
              <ShieldCheck className="h-4 w-4 text-[#4ade80]" />
              <span>Run {recordCount}-Record Demo</span>
            </>
          )}
        </button>

        {/* Upload Data Button */}
        <button
          onClick={onOpenUpload}
          className="flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-[#131713] hover:bg-[#1c221d] border border-[#212822] text-[#f1f5f0] text-xs font-medium transition-colors"
        >
          <Upload className="h-3.5 w-3.5 text-[#8b9489]" />
          <span className="hidden sm:inline">Upload Data</span>
        </button>

        {/* User Profile Chip (FC / Finance Controller) */}
        <div className="flex items-center space-x-2.5 pl-2 border-l border-[#212822]">
          <div className="h-9 w-9 rounded-full bg-[#182219] border border-[#e5b842]/50 text-[#e5b842] flex items-center justify-center font-bold text-xs shadow-sm">
            FC
          </div>
          <div className="hidden xl:block text-left">
            <div className="text-xs font-semibold text-[#f1f5f0]">Finance Controller</div>
            <div className="text-[10px] text-[#8b9489] flex items-center space-x-0.5">
              <span>Admin</span>
              <span className="text-[9px]">›</span>
            </div>
          </div>
        </div>

      </div>
    </header>
  );
};
