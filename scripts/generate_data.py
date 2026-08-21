import os
import sys
import argparse
import pandas as pd

# Add root directory to python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.data.data_generator import generate_synthetic_financial_dataset

def main():
    parser = argparse.ArgumentParser(description="Generate synthetic financial reconciliation datasets.")
    parser.add_argument("--count", type=int, default=100, help="Number of bank transaction records (e.g. 50, 100, 250, 500)")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic random seed")
    parser.add_argument("--outdir", type=str, default="data_export", help="Output directory for CSV files")
    
    args = parser.parse_args()
    
    print(f"Generating {args.count} synthetic financial records (seed={args.seed})...")
    txns, invoices, ledgers = generate_synthetic_financial_dataset(record_count=args.count, seed=args.seed)
    
    os.makedirs(args.outdir, exist_ok=True)
    
    df_txns = pd.DataFrame([t.model_dump() for t in txns])
    df_invoices = pd.DataFrame([i.model_dump() for i in invoices])
    df_ledgers = pd.DataFrame([l.model_dump() for l in ledgers])
    
    txn_path = os.path.join(args.outdir, "bank_transactions.csv")
    inv_path = os.path.join(args.outdir, "invoices.csv")
    led_path = os.path.join(args.outdir, "ledger.csv")
    
    df_txns.to_csv(txn_path, index=False)
    df_invoices.to_csv(inv_path, index=False)
    df_ledgers.to_csv(led_path, index=False)
    
    print(f"✓ Saved {len(df_txns)} bank transactions to {txn_path}")
    print(f"✓ Saved {len(df_invoices)} invoices to {inv_path}")
    print(f"✓ Saved {len(df_ledgers)} ledger entries to {led_path}")
    print("Done!")

if __name__ == "__main__":
    main()
