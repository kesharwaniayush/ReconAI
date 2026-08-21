import React, { useState } from "react";
import { 
  Layers, 
  BarChart3, 
  Table2, 
  AlertTriangle, 
  CheckCircle2, 
  History, 
  MessageSquareCode, 
  Settings2, 
  Upload, 
  Download, 
  Play, 
  Sparkles,
  RefreshCw,
  ChevronDown
} from "lucide-react";

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  onRunDemo: (count?: number) => void;
  onOpenUpload: () => void;
  onOpenReport: () => void;
  isRunningDemo: boolean;
  recordCount: number;
  setRecordCount: (count: number) => void;
  matchRate?: number;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
  onRunDemo,
  onOpenUpload,
  onOpenReport,
  isRunningDemo,
  recordCount,
  setRecordCount,
  matchRate = 92.0
}) => {
  const [showSizeDropdown, setShowSizeDropdown] = useState<boolean>(false);

  const navItems = [
    { id: "dashboard", label: "Dashboard", shortLabel: "Dashboard", icon: BarChart3 },
    { id: "reconciliation", label: "Reconciliation", shortLabel: "Recon", icon: Table2 },
    { id: "exceptions", label: "Exceptions", shortLabel: "Exceptions", icon: AlertTriangle, badge: "Queue" },
    { id: "evaluation", label: "Evaluation", shortLabel: "Evaluation", icon: CheckCircle2 },
    { id: "audit", label: "Audit Trail", shortLabel: "Audit", icon: History },
    { id: "controller", label: "Controller AI", shortLabel: "Controller", icon: MessageSquareCode, isAi: true },
    { id: "settings", label: "Settings", shortLabel: "Settings", icon: Settings2 },
  ];

  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-800/80 glass-panel bg-slate-950/95 backdrop-blur-md">
      <div className="w-full max-w-[1600px] mx-auto px-3 sm:px-4 lg:px-6">
        <div className="flex items-center justify-between h-16 gap-2">
          
          {/* 1. Left: Brand & Logo */}
          <div className="flex items-center space-x-2.5 shrink-0">
            <div className="h-9 w-9 rounded-xl bg-gradient-to-tr from-cyan-600 via-sky-500 to-emerald-400 flex items-center justify-center shadow-md shadow-cyan-500/20">
              <Layers className="h-5 w-5 text-white" />
            </div>
            <div className="hidden sm:block">
              <div className="flex items-center space-x-1.5">
                <span className="text-lg font-bold tracking-tight bg-gradient-to-r from-white via-slate-100 to-slate-300 bg-clip-text text-transparent">
                  ReconAI
                </span>
                <span className="px-1.5 py-0.5 text-[10px] font-bold uppercase tracking-wider rounded-md bg-cyan-950/90 text-cyan-400 border border-cyan-800/50">
                  Controller
                </span>
              </div>
              <p className="text-[10px] text-slate-400 font-medium">Autonomous Finance Ops</p>
            </div>
          </div>

          {/* 2. Center: Navigation Tabs (Responsive) */}
          <nav className="hidden xl:flex items-center space-x-1 shrink-0">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`relative flex items-center space-x-1.5 px-2.5 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                    isActive
                      ? "bg-slate-800 text-cyan-400 shadow-sm border border-slate-700/80"
                      : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60"
                  }`}
                >
                  <Icon className={`h-3.5 w-3.5 ${isActive ? "text-cyan-400" : "text-slate-400"}`} />
                  <span>{item.label}</span>
                  {item.isAi && (
                    <span className="flex h-1.5 w-1.5 relative">
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75"></span>
                      <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-cyan-500"></span>
                    </span>
                  )}
                  {item.badge && (
                    <span className="px-1 py-0.2 text-[9px] font-bold rounded-full bg-rose-500/20 text-rose-300 border border-rose-500/30">
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Medium screen Navigation Tabs (md to xl) */}
          <nav className="hidden md:flex xl:hidden items-center space-x-1 shrink-0">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  title={item.label}
                  className={`relative flex items-center space-x-1 px-2 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                    isActive
                      ? "bg-slate-800 text-cyan-400 shadow-sm border border-slate-700/80"
                      : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60"
                  }`}
                >
                  <Icon className={`h-3.5 w-3.5 ${isActive ? "text-cyan-400" : "text-slate-400"}`} />
                  <span>{item.shortLabel}</span>
                  {item.isAi && (
                    <span className="flex h-1.5 w-1.5 relative">
                      <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-cyan-500"></span>
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* 3. Right: Action Controls (ALWAYS visible and never truncated) */}
          <div className="flex items-center space-x-2 shrink-0">
            
            {/* Record Size Dropdown / Compact Selector */}
            <div className="relative">
              <button
                onClick={() => setShowSizeDropdown(!showSizeDropdown)}
                className="flex items-center space-x-1 px-2.5 py-1.5 rounded-lg bg-slate-900 border border-slate-800 hover:border-slate-700 text-xs font-semibold text-slate-200 transition-colors"
                title="Select dataset size"
              >
                <span className="text-cyan-400">{recordCount}</span>
                <span className="text-slate-400 font-normal">recs</span>
                <ChevronDown className="h-3 w-3 text-slate-400" />
              </button>

              {showSizeDropdown && (
                <div className="absolute right-0 mt-1.5 w-32 rounded-xl bg-slate-900 border border-slate-800 shadow-2xl p-1 z-50 animate-fade-in">
                  {[50, 100, 250, 500].map((count) => (
                    <button
                      key={count}
                      onClick={() => {
                        setRecordCount(count);
                        setShowSizeDropdown(false);
                      }}
                      className={`w-full text-left px-3 py-1.5 rounded-lg text-xs font-medium transition-colors flex items-center justify-between ${
                        recordCount === count
                          ? "bg-cyan-600/20 text-cyan-300 font-bold"
                          : "text-slate-300 hover:bg-slate-800 hover:text-white"
                      }`}
                    >
                      <span>{count} records</span>
                      {recordCount === count && <span className="text-cyan-400 text-xs">✓</span>}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Run Demo Button */}
            <button
              onClick={() => onRunDemo(recordCount)}
              disabled={isRunningDemo}
              className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-bold bg-gradient-to-r from-cyan-500 via-blue-600 to-indigo-600 hover:from-cyan-400 hover:to-blue-500 text-white shadow-md shadow-cyan-500/20 transition-all active:scale-95 disabled:opacity-50 shrink-0"
            >
              {isRunningDemo ? (
                <>
                  <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                  <span className="hidden sm:inline">Running...</span>
                </>
              ) : (
                <>
                  <Play className="h-3.5 w-3.5 fill-current" />
                  <span>Demo</span>
                </>
              )}
            </button>

            {/* Upload CSV Button */}
            <button
              onClick={onOpenUpload}
              title="Upload CSV / JSON Datasets"
              className="flex items-center space-x-1 px-2.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-800 hover:border-slate-700 text-slate-200 hover:text-white text-xs font-medium transition-colors shrink-0"
            >
              <Upload className="h-3.5 w-3.5 text-cyan-400" />
              <span className="hidden lg:inline">Upload</span>
            </button>

            {/* Download Report Button */}
            <button
              onClick={onOpenReport}
              title="Download Executive Audit Report"
              className="flex items-center space-x-1 px-2.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-800 hover:border-slate-700 text-slate-200 hover:text-white text-xs font-medium transition-colors shrink-0"
            >
              <Download className="h-3.5 w-3.5 text-emerald-400" />
              <span className="hidden lg:inline">Report</span>
            </button>

          </div>
        </div>

        {/* Mobile Navigation Row (under md breakpoint) */}
        <div className="md:hidden flex items-center space-x-1 py-2 overflow-x-auto border-t border-slate-800/60 no-scrollbar">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center space-x-1 px-2.5 py-1 rounded-lg text-xs whitespace-nowrap font-medium transition-colors ${
                  isActive
                    ? "bg-slate-800 text-cyan-400"
                    : "text-slate-400 hover:text-slate-200"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                <span>{item.shortLabel}</span>
              </button>
            );
          })}
        </div>
      </div>
    </header>
  );
};
