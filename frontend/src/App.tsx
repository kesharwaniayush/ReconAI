import React, { useState, useEffect } from "react";
import { Navbar } from "./components/Navbar";
import { DashboardView } from "./components/views/DashboardView";
import { ReconciliationView } from "./components/views/ReconciliationView";
import { ExceptionsView } from "./components/views/ExceptionsView";
import { EvaluationView } from "./components/views/EvaluationView";
import { AuditTrailView } from "./components/views/AuditTrailView";
import { FinanceControllerChatView } from "./components/views/FinanceControllerChatView";
import { SettingsView } from "./components/views/SettingsView";
import { ExplainableAIDrawer } from "./components/modals/ExplainableAIDrawer";
import { UploadModal } from "./components/modals/UploadModal";
import { ReportModal } from "./components/modals/ReportModal";
import { ReconciliationSummary, EvaluationMetrics } from "./types/recon";
import { fetchSummary, fetchEvaluation, generateDemoData } from "./lib/api";

export function App() {
  const [activeTab, setActiveTab] = useState<string>("dashboard");
  const [summary, setSummary] = useState<ReconciliationSummary | null>(null);
  const [evaluation, setEvaluation] = useState<EvaluationMetrics | null>(null);
  const [recordCount, setRecordCount] = useState<number>(100);
  const [isRunningDemo, setIsRunningDemo] = useState<boolean>(false);
  const [pipelineStep, setPipelineStep] = useState<number>(0);
  
  // Modals & Drawers
  const [explainTxnId, setExplainTxnId] = useState<string | null>(null);
  const [isUploadOpen, setIsUploadOpen] = useState<boolean>(false);
  const [isReportOpen, setIsReportOpen] = useState<boolean>(false);

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      const [sum, ev] = await Promise.all([
        fetchSummary(),
        fetchEvaluation().catch(() => null)
      ]);
      setSummary(sum);
      setEvaluation(ev);
    } catch (e) {
      console.error("Initial load error:", e);
    }
  };

  const handleRunDemo = async (count: number = recordCount) => {
    setIsRunningDemo(true);
    setPipelineStep(0);

    // Step-by-step progress animation
    const stepInterval = setInterval(() => {
      setPipelineStep((prev) => (prev < 5 ? prev + 1 : prev));
    }, 250);

    try {
      await generateDemoData(count, 42);
      clearInterval(stepInterval);
      setPipelineStep(5);
      await loadInitialData();
    } catch (e) {
      console.error("Error executing demo run:", e);
    } finally {
      clearInterval(stepInterval);
      setTimeout(() => {
        setIsRunningDemo(false);
        setPipelineStep(0);
      }, 500);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      {/* Top Navbar */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        onRunDemo={() => handleRunDemo(recordCount)}
        onOpenUpload={() => setIsUploadOpen(true)}
        onOpenReport={() => setIsReportOpen(true)}
        isRunningDemo={isRunningDemo}
        recordCount={recordCount}
        setRecordCount={setRecordCount}
        matchRate={summary?.match_rate}
      />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {activeTab === "dashboard" && (
          <DashboardView
            summary={summary}
            evaluation={evaluation}
            isRunningDemo={isRunningDemo}
            pipelineStep={pipelineStep}
            onRunDemo={() => handleRunDemo(recordCount)}
            onNavigateTab={setActiveTab}
            onOpenExplain={setExplainTxnId}
          />
        )}

        {activeTab === "reconciliation" && (
          <ReconciliationView onOpenExplain={setExplainTxnId} />
        )}

        {activeTab === "exceptions" && (
          <ExceptionsView
            onOpenExplain={setExplainTxnId}
            onRefreshSummary={loadInitialData}
          />
        )}

        {activeTab === "evaluation" && (
          <EvaluationView />
        )}

        {activeTab === "audit" && (
          <AuditTrailView />
        )}

        {activeTab === "controller" && (
          <FinanceControllerChatView onOpenExplain={setExplainTxnId} />
        )}

        {activeTab === "settings" && (
          <SettingsView onRefresh={loadInitialData} />
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800/60 py-4 text-center text-xs text-slate-500">
        <p>ReconAI — Autonomous AI Finance Operations & Reconciliation Controller • Built with Multi-Stage Verification</p>
      </footer>

      {/* Modals & Explainable AI Drawer */}
      <ExplainableAIDrawer
        txnId={explainTxnId}
        onClose={() => setExplainTxnId(null)}
        onRefresh={loadInitialData}
      />

      <UploadModal
        isOpen={isUploadOpen}
        onClose={() => setIsUploadOpen(false)}
        onUploadSuccess={() => {
          loadInitialData();
          setActiveTab("reconciliation");
        }}
      />

      <ReportModal
        isOpen={isReportOpen}
        onClose={() => setIsReportOpen(false)}
        summary={summary}
        evaluation={evaluation}
      />
    </div>
  );
}

export default App;
