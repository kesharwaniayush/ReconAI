import React, { useState } from "react";
import { X, Upload, FileText, CheckCircle2, AlertCircle, Download } from "lucide-react";
import { uploadFinancialFiles } from "../../lib/api";

interface UploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  onUploadSuccess: () => void;
}

export const UploadModal: React.FC<UploadModalProps> = ({ isOpen, onClose, onUploadSuccess }) => {
  const [bankFile, setBankFile] = useState<File | null>(null);
  const [invoicesFile, setInvoicesFile] = useState<File | null>(null);
  const [ledgerFile, setLedgerFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!bankFile && !invoicesFile && !ledgerFile) {
      setErrorMessage("Please select at least one CSV file to upload.");
      return;
    }

    setIsUploading(true);
    setErrorMessage(null);

    const formData = new FormData();
    if (bankFile) formData.append("bank_file", bankFile);
    if (invoicesFile) formData.append("invoices_file", invoicesFile);
    if (ledgerFile) formData.append("ledger_file", ledgerFile);

    try {
      await uploadFinancialFiles(formData);
      onUploadSuccess();
      onClose();
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to process uploaded files.");
    } finally {
      setIsUploading(false);
    }
  };

  const downloadSampleTemplate = (type: "bank" | "invoice" | "ledger") => {
    let content = "";
    let filename = "";
    if (type === "bank") {
      content = "transaction_id,transaction_date,amount,currency,vendor_name,description,reference_number,payment_method\nTXN-9001,2026-08-10,50000.00,INR,AWS,Cloud Hosting Infrastructure,REF100200,NEFT\n";
      filename = "sample_bank_transactions.csv";
    } else if (type === "invoice") {
      content = "invoice_id,invoice_date,vendor_name,amount,currency,purchase_order,description,status\nINV-9001,2026-08-09,AWS,50000.00,INR,REF100200,Monthly AWS Cloud EC2,ISSUED\n";
      filename = "sample_invoices.csv";
    } else {
      content = "ledger_id,posting_date,account,vendor_name,amount,reference,description,debit_credit\nLED-9001,2026-08-10,6010 - IT Cloud,AWS,50000.00,REF100200,Accrual for cloud,DEBIT\n";
      filename = "sample_ledger.csv";
    }

    const blob = new Blob([content], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-fade-in">
      <div className="w-full max-w-xl bg-slate-950 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden glass-panel">
        {/* Header */}
        <div className="p-5 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center space-x-2.5">
            <div className="p-2 rounded-xl bg-cyan-950 border border-cyan-800 text-cyan-400">
              <Upload className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-white">Upload Financial Datasets</h2>
              <p className="text-xs text-slate-400">Import Bank Statements, Invoices, and General Ledger CSVs</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Form Body */}
        <form onSubmit={handleSubmit} className="p-6 space-y-4 text-xs">
          {errorMessage && (
            <div className="p-3 rounded-xl bg-rose-950/80 border border-rose-500/50 text-rose-200 flex items-center space-x-2">
              <AlertCircle className="h-4 w-4 text-rose-400 shrink-0" />
              <span>{errorMessage}</span>
            </div>
          )}

          {/* 1. Bank Transactions File */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <label className="font-semibold text-slate-300">1. Bank Transactions CSV</label>
              <button
                type="button"
                onClick={() => downloadSampleTemplate("bank")}
                className="text-[11px] text-cyan-400 hover:text-cyan-300 flex items-center space-x-1"
              >
                <Download className="h-3 w-3" />
                <span>Template</span>
              </button>
            </div>
            <input
              type="file"
              accept=".csv"
              onChange={(e) => setBankFile(e.target.files?.[0] || null)}
              className="w-full text-xs text-slate-400 file:mr-3 file:py-2 file:px-3 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-slate-900 file:text-cyan-400 hover:file:bg-slate-800 cursor-pointer bg-slate-900/50 p-2 rounded-xl border border-slate-800"
            />
            {bankFile && <span className="text-[11px] text-emerald-400 block">✓ Selected: {bankFile.name}</span>}
          </div>

          {/* 2. Invoices File */}
          <div className="space-y-1.5 pt-2 border-t border-slate-800/60">
            <div className="flex items-center justify-between">
              <label className="font-semibold text-slate-300">2. Invoices (Accounts Payable) CSV</label>
              <button
                type="button"
                onClick={() => downloadSampleTemplate("invoice")}
                className="text-[11px] text-indigo-400 hover:text-indigo-300 flex items-center space-x-1"
              >
                <Download className="h-3 w-3" />
                <span>Template</span>
              </button>
            </div>
            <input
              type="file"
              accept=".csv"
              onChange={(e) => setInvoicesFile(e.target.files?.[0] || null)}
              className="w-full text-xs text-slate-400 file:mr-3 file:py-2 file:px-3 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-slate-900 file:text-indigo-400 hover:file:bg-slate-800 cursor-pointer bg-slate-900/50 p-2 rounded-xl border border-slate-800"
            />
            {invoicesFile && <span className="text-[11px] text-emerald-400 block">✓ Selected: {invoicesFile.name}</span>}
          </div>

          {/* 3. Ledger File */}
          <div className="space-y-1.5 pt-2 border-t border-slate-800/60">
            <div className="flex items-center justify-between">
              <label className="font-semibold text-slate-300">3. General Ledger CSV (Optional)</label>
              <button
                type="button"
                onClick={() => downloadSampleTemplate("ledger")}
                className="text-[11px] text-purple-400 hover:text-purple-300 flex items-center space-x-1"
              >
                <Download className="h-3 w-3" />
                <span>Template</span>
              </button>
            </div>
            <input
              type="file"
              accept=".csv"
              onChange={(e) => setLedgerFile(e.target.files?.[0] || null)}
              className="w-full text-xs text-slate-400 file:mr-3 file:py-2 file:px-3 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-slate-900 file:text-purple-400 hover:file:bg-slate-800 cursor-pointer bg-slate-900/50 p-2 rounded-xl border border-slate-800"
            />
            {ledgerFile && <span className="text-[11px] text-emerald-400 block">✓ Selected: {ledgerFile.name}</span>}
          </div>

          {/* Action Buttons */}
          <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-800">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-slate-300 hover:text-white transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isUploading}
              className="px-5 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-bold shadow-md shadow-cyan-500/20 active:scale-95 disabled:opacity-50"
            >
              {isUploading ? "Uploading & Reconciling..." : "Upload & Reconcile"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
