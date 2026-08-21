import React, { useState, useEffect } from "react";
import { 
  Settings2, 
  Save, 
  Check, 
  RotateCcw, 
  Sliders, 
  ShieldCheck, 
  Sparkles,
  Info
} from "lucide-react";
import { ReconciliationSettings } from "../../types/recon";
import { fetchSettings, updateSettings } from "../../lib/api";

interface SettingsViewProps {
  onRefresh: () => void;
}

export const SettingsView: React.FC<SettingsViewProps> = ({ onRefresh }) => {
  const [settings, setSettings] = useState<ReconciliationSettings>({
    auto_match_threshold: 90.0,
    partial_match_threshold: 75.0,
    amount_tolerance_percent: 1.0,
    amount_tolerance_abs: 100.0,
    date_tolerance_days: 5,
    enable_llm_reasoning: true,
    vendor_weight: 0.35,
    amount_weight: 0.30,
    date_weight: 0.15,
    reference_weight: 0.10,
    description_weight: 0.10
  });
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isSaving, setIsSaving] = useState<boolean>(false);
  const [savedSuccess, setSavedSuccess] = useState<boolean>(false);

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    setIsLoading(true);
    try {
      const data = await fetchSettings();
      setSettings(data);
    } catch (e) {
      console.error("Error loading settings:", e);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSave = async () => {
    setIsSaving(true);
    try {
      const updated = await updateSettings(settings);
      setSettings(updated);
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 3000);
      onRefresh();
    } catch (e) {
      console.error("Error updating settings:", e);
    } finally {
      setIsSaving(false);
    }
  };

  const handleResetDefaults = () => {
    setSettings({
      auto_match_threshold: 90.0,
      partial_match_threshold: 75.0,
      amount_tolerance_percent: 1.0,
      amount_tolerance_abs: 100.0,
      date_tolerance_days: 5,
      enable_llm_reasoning: true,
      vendor_weight: 0.35,
      amount_weight: 0.30,
      date_weight: 0.15,
      reference_weight: 0.10,
      description_weight: 0.10
    });
  };

  if (isLoading) {
    return (
      <div className="p-12 text-center text-slate-400 glass-panel rounded-2xl">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500 mb-2"></div>
        <p>Loading reconciliation engine policies...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-4xl">
      {/* Header */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800/80 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <Settings2 className="h-6 w-6 text-cyan-400" />
            <h1 className="text-xl font-bold text-white">Reconciliation Policies & Thresholds</h1>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Configure matching tolerance limits, AI reasoning toggles, and confidence boundaries.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={handleResetDefaults}
            className="px-3.5 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs font-semibold text-slate-300 hover:text-white hover:bg-slate-800 transition-colors flex items-center space-x-1.5"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            <span>Reset Defaults</span>
          </button>
          <button
            onClick={handleSave}
            disabled={isSaving}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white text-xs font-bold shadow-md shadow-cyan-500/20 transition-all flex items-center space-x-1.5 active:scale-95 disabled:opacity-50"
          >
            {savedSuccess ? <Check className="h-4 w-4" /> : <Save className="h-4 w-4" />}
            <span>{savedSuccess ? "Policy Saved!" : "Save Policy"}</span>
          </button>
        </div>
      </div>

      {/* Thresholds Card */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800/80 space-y-5">
        <div className="flex items-center space-x-2 text-white font-bold text-sm">
          <Sliders className="h-4 w-4 text-cyan-400" />
          <span>Confidence Thresholds</span>
        </div>

        {/* Auto Match Threshold */}
        <div className="space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-300 font-medium">Auto-Match Threshold (High Confidence)</span>
            <span className="font-mono font-bold text-emerald-400">{settings.auto_match_threshold}%</span>
          </div>
          <input
            type="range"
            min="80"
            max="98"
            step="1"
            value={settings.auto_match_threshold}
            onChange={(e) => setSettings({ ...settings, auto_match_threshold: parseFloat(e.target.value) })}
            className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-emerald-500"
          />
          <p className="text-[11px] text-slate-500">
            Transactions with confidence scores at or above this score are automatically reconciled without human intervention.
          </p>
        </div>

        {/* Partial Match Threshold */}
        <div className="space-y-2 pt-2 border-t border-slate-800/60">
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-300 font-medium">Partial Match Threshold (Review Queue)</span>
            <span className="font-mono font-bold text-amber-400">{settings.partial_match_threshold}%</span>
          </div>
          <input
            type="range"
            min="60"
            max="85"
            step="1"
            value={settings.partial_match_threshold}
            onChange={(e) => setSettings({ ...settings, partial_match_threshold: parseFloat(e.target.value) })}
            className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-amber-500"
          />
          <p className="text-[11px] text-slate-500">
            Records scoring between Partial Match and Auto Match threshold are sent to human triage with suggested discrepancies.
          </p>
        </div>
      </div>

      {/* Tolerances Card */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800/80 space-y-5">
        <div className="flex items-center space-x-2 text-white font-bold text-sm">
          <ShieldCheck className="h-4 w-4 text-cyan-400" />
          <span>Operational Tolerances</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {/* Amount tolerance abs */}
          <div>
            <label className="text-xs text-slate-300 font-medium block mb-1">Max Absolute Amount Variance (₹)</label>
            <input
              type="number"
              value={settings.amount_tolerance_abs}
              onChange={(e) => setSettings({ ...settings, amount_tolerance_abs: parseFloat(e.target.value) || 0 })}
              className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500"
            />
            <span className="text-[10px] text-slate-500 block mt-1">Direct fee / rounding difference allowed</span>
          </div>

          {/* Date tolerance days */}
          <div>
            <label className="text-xs text-slate-300 font-medium block mb-1">Max Settlement Date Window (Days)</label>
            <input
              type="number"
              value={settings.date_tolerance_days}
              onChange={(e) => setSettings({ ...settings, date_tolerance_days: parseInt(e.target.value) || 1 })}
              className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500"
            />
            <span className="text-[10px] text-slate-500 block mt-1">Allowed lag between invoice issuance and bank settlement</span>
          </div>
        </div>
      </div>

      {/* LLM Reasoning Toggle */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800/80 flex items-center justify-between">
        <div>
          <div className="flex items-center space-x-2">
            <Sparkles className="h-4 w-4 text-cyan-400" />
            <h3 className="text-sm font-bold text-white">Stage 5: LLM Reasoning on Ambiguous Cases</h3>
          </div>
          <p className="text-xs text-slate-400 mt-1 max-w-lg">
            When enabled, ambiguous matches trigger structured JSON financial reasoning to diagnose tax withholding, bank charges, and date lags.
          </p>
        </div>

        <label className="relative inline-flex items-center cursor-pointer">
          <input
            type="checkbox"
            checked={settings.enable_llm_reasoning}
            onChange={(e) => setSettings({ ...settings, enable_llm_reasoning: e.target.checked })}
            className="sr-only peer"
          />
          <div className="w-11 h-6 bg-slate-900 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-cyan-600"></div>
        </label>
      </div>
    </div>
  );
};
