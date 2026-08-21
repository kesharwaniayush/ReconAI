import React from "react";
import { 
  LayoutDashboard, 
  Table2, 
  AlertTriangle, 
  CheckCircle2, 
  History, 
  MessageSquareCode, 
  FileText, 
  Settings, 
  BookOpen, 
  ChevronLeft, 
  ChevronRight,
  ShieldCheck
} from "lucide-react";

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  exceptionCount: number;
  isCollapsed: boolean;
  setIsCollapsed: (collapsed: boolean) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  setActiveTab,
  exceptionCount,
  isCollapsed,
  setIsCollapsed
}) => {
  const navItems = [
    { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
    { id: "reconciliation", label: "Reconciliation", icon: Table2 },
    { id: "exceptions", label: "Exceptions", icon: AlertTriangle, badge: exceptionCount },
    { id: "evaluation", label: "Evaluation", icon: CheckCircle2 },
    { id: "audit", label: "Audit Trail", icon: History },
    { id: "controller", label: "Controller AI", icon: MessageSquareCode },
    { id: "reports", label: "Reports", icon: FileText },
    { id: "settings", label: "Settings", icon: Settings },
  ];

  return (
    <aside 
      className={`fixed top-0 left-0 bottom-0 z-40 bg-[#0d110e] border-r border-[#212822] flex flex-col justify-between transition-all duration-300 ${
        isCollapsed ? "w-20" : "w-64"
      }`}
    >
      {/* Top Section: Brand Logo & Navigation */}
      <div>
        {/* Brand Header */}
        <div className="h-20 px-5 flex items-center border-b border-[#1c221d]">
          <div className="flex items-center space-x-3">
            {/* Hexagon/Cube Gold Icon */}
            <div className="h-10 w-10 shrink-0 rounded-xl bg-gradient-to-tr from-[#cca230] to-[#f3cf65] p-0.5 flex items-center justify-center shadow-lg shadow-amber-500/10">
              <div className="h-full w-full bg-[#121612] rounded-[10px] flex items-center justify-center">
                <svg className="h-5 w-5 text-[#e5b842]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M12 2L2 7l10 5 10-5-10-5z" />
                  <path d="M2 17l10 5 10-5" />
                  <path d="M2 12l10 5 10-5" />
                </svg>
              </div>
            </div>
            
            {!isCollapsed && (
              <div className="overflow-hidden">
                <h1 className="text-lg font-bold text-[#e5b842] tracking-tight leading-none">
                  ReconAI
                </h1>
                <p className="text-[11px] text-[#8b9489] font-medium mt-1">Finance Controller</p>
              </div>
            )}
          </div>
        </div>

        {/* Navigation Items */}
        <nav className="p-3 space-y-1.5 mt-2">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                title={isCollapsed ? item.label : undefined}
                className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all ${
                  isActive
                    ? "bg-[#182219] text-[#e5b842] border border-[#2d3a2e] shadow-sm"
                    : "text-[#9aa599] hover:text-[#f1f5f0] hover:bg-[#141a15]"
                }`}
              >
                <div className="flex items-center space-x-3">
                  <Icon className={`h-4 w-4 ${isActive ? "text-[#e5b842]" : "text-[#7c887a]"}`} />
                  {!isCollapsed && <span>{item.label}</span>}
                </div>

                {!isCollapsed && item.badge !== undefined && item.badge > 0 && (
                  <span className="px-2 py-0.5 text-[10px] font-bold rounded-full bg-[#ef4444] text-white">
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Bottom Section: System Status & Toggle */}
      <div className="p-3 border-t border-[#1c221d] space-y-2">
        {/* System Status Card */}
        {!isCollapsed ? (
          <div className="p-3 rounded-xl bg-[#131713] border border-[#212822]">
            <div className="flex items-center space-x-2">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#22c55e] opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-[#22c55e]"></span>
              </span>
              <span className="text-xs font-semibold text-[#f1f5f0]">System Status</span>
            </div>
            <p className="text-[11px] text-[#22c55e] font-medium mt-1">All Systems Operational</p>
            <p className="text-[10px] text-[#6b756a] mt-0.5">Last updated: 2 mins ago</p>
          </div>
        ) : (
          <div className="flex justify-center p-2">
            <span className="relative flex h-2.5 w-2.5" title="All Systems Operational">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#22c55e] opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-[#22c55e]"></span>
            </span>
          </div>
        )}

        {/* Documentation Link */}
        <button
          onClick={() => setActiveTab("reports")}
          className="w-full flex items-center space-x-3 px-3.5 py-2 rounded-xl text-xs text-[#9aa599] hover:text-white hover:bg-[#141a15] transition-colors"
        >
          <BookOpen className="h-4 w-4 text-[#7c887a]" />
          {!isCollapsed && <span>Documentation</span>}
        </button>

        {/* Collapse Toggle */}
        <button
          onClick={() => setIsCollapsed(!isCollapsed)}
          className="w-full flex items-center space-x-3 px-3.5 py-2 rounded-xl text-xs text-[#9aa599] hover:text-white hover:bg-[#141a15] transition-colors"
        >
          {isCollapsed ? (
            <ChevronRight className="h-4 w-4 text-[#7c887a] mx-auto" />
          ) : (
            <>
              <ChevronLeft className="h-4 w-4 text-[#7c887a]" />
              <span>Collapse Sidebar</span>
            </>
          )}
        </button>
      </div>
    </aside>
  );
};
