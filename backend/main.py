import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.models.database import init_db, get_db, ReconciliationResultModel
from backend.api.routes import router
from backend.services.data.data_generator import generate_synthetic_financial_dataset
from backend.services.reconciliation.engine import ReconciliationEngine

# Ensure DB tables exist on module load
init_db()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ensure default baseline data exists if empty
    db_generator = get_db()
    db = next(db_generator)
    try:
        existing_results = db.query(ReconciliationResultModel).count()
        if existing_results == 0:
            print("[Startup] Initializing default 100-record synthetic reconciliation dataset...")
            txns, invoices, ledgers = generate_synthetic_financial_dataset(record_count=100, seed=42)
            engine = ReconciliationEngine(db)
            engine.run_reconciliation(txns, invoices, ledgers)
            print("[Startup] Default reconciliation complete.")
    except Exception as e:
        print(f"[Startup Error] {e}")
    finally:
        db.close()
        
    yield
    # Shutdown

app = FastAPI(
    title="ReconAI — AI Finance Reconciliation Controller",
    description="Enterprise Multi-Stage AI Financial Reconciliation Engine",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(router)

# Mount frontend build if available
frontend_dist = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "dist")
if os.path.exists(frontend_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")
    
    @app.get("/")
    async def serve_index():
        return FileResponse(os.path.join(frontend_dist, "index.html"))

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = os.path.join(frontend_dist, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))
else:
    @app.get("/")
    def root():
        return {
            "name": "ReconAI — AI Finance Reconciliation Controller",
            "status": "RUNNING",
            "version": "1.0.0",
            "docs": "/docs",
            "api": "/api/reconciliation/summary"
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
