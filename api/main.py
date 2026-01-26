import uvicorn
import os
import time
import subprocess
import signal
import sys
from fastapi import FastAPI, BackgroundTasks, HTTPException
from contextlib import asynccontextmanager

# Add root directory to sys.path to allow module imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from extraction.timeline_processor import process_novel
from reasoning.engine import check_consistency
import pandas as pd
from tqdm import tqdm

# --- Global State Variables ---
# Holds the reference to the external Pathway ingestion process
pathway_process = None

# --- Lifespan Manager ---
# Defines the startup and shutdown logic for the API application.
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application Lifecycle Manager.
    1. Checks if novel data needs processing.
    2. Launches the Vector Store (Pathway) in a background subprocess.
    3. Handles graceful shutdown of the subprocess on exit.
    """
    global pathway_process
    print("\n⚡ SYSTEM STARTUP INITIATED ⚡")

    # Step 1: Data Extraction (Input Processing)
    # Checks if the processed JSONL file exists. If not, runs the extraction pipeline.
    if not os.path.exists("data/processed/monte_cristo.jsonl"):
        print("📖 Processed data not found. Running Extraction...")
        os.makedirs("data/processed", exist_ok=True)
        try:
            # Create a dummy novel file if it doesn't exist (for testing purposes)
            if not os.path.exists("data/novels/monte_cristo.txt"):
                 os.makedirs("data/novels", exist_ok=True)
                 with open("data/novels/monte_cristo.txt", "w") as f:
                     f.write("Dummy novel content for testing.")

            process_novel("data/novels/monte_cristo.txt", "data/processed/monte_cristo.jsonl")
            
            # Process secondary novels if present
            if os.path.exists("data/novels/castaways.txt"):
                process_novel("data/novels/castaways.txt", "data/processed/castaways.jsonl")
        except Exception as e:
            print(f"❌ Extraction failed: {e}")
    else:
        print("✅ Data already processed. Skipping extraction.")

    # Step 2: Vector Store Launch (Background Service)
    # Spawns 'ingestion/ingest.py' as a separate process to handle RAG queries.
    print("🚀 Launching Pathway Vector Store (ingestion/ingest.py)...")
    try:
        pathway_process = subprocess.Popen(
            [sys.executable, "ingestion/ingest.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        print("⏳ Waiting 10s for Pathway to initialize...")
        time.sleep(10) # Wait for port 8000 to become active
        print("✅ Pathway Server should be running on port 8000.")
    except Exception as e:
        print(f"❌ Failed to start Pathway: {e}")

    yield # Control yields to the FastAPI application here

    # Step 3: Graceful Shutdown
    # Ensures the subprocess is killed when the API stops.
    print("\n🛑 SHUTTING DOWN SYSTEM...")
    if pathway_process:
        print("   Killing Pathway subprocess...")
        pathway_process.terminate()
        pathway_process.wait()
    print("✅ System Shutdown Complete.")


# --- FASTAPI Application Setup ---
app = FastAPI(title="Narrative Consistency Engine", lifespan=lifespan)

# --- API Endpoints ---

@app.get("/")
def health_check():
    """
    Health Check Endpoint.
    Returns the status of the orchestration services.
    """
    return {"status": "online", "modules": ["extraction", "ingestion", "reasoning"]}

@app.post("/analyze/single")
def analyze_backstory(backstory: str):
    """
    Single Analysis Endpoint.
    Accepts a backstory string and runs the Consistency Engine against it.
    Returns: Prediction (1/0), Status, and Rationale.
    """
    try:
        prediction, rationale = check_consistency(backstory)
        return {
            "prediction": prediction,
            "status": "Consistent" if prediction == 1 else "Contradict",
            "rationale": rationale
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def run_batch_job():
    """
    Background Task: Batch Job Execution.
    Reads 'data/test.csv', processes all rows, and saves 'results.csv'.
    """
    print("🔄 Starting Batch Generation...")
    try:
        if not os.path.exists("data/test.csv"):
             print("No test.csv found.")
             return

        df = pd.read_csv("data/test.csv")
        results = []
        for index, row in df.iterrows():
            story_id = row.get('story_id', index)
            backstory = row['backstory']
            pred, rationale = check_consistency(backstory)
            results.append({
                "story_id": story_id,
                "prediction": pred,
                "rationale": rationale
            })
        
        pd.DataFrame(results).to_csv("results.csv", index=False)
        print("✅ results.csv generated successfully.")
    except Exception as e:
        print(f"❌ Batch job failed: {e}")

@app.post("/run-full-test")
def trigger_batch_processing(background_tasks: BackgroundTasks):
    """
    Batch Trigger Endpoint.
    Starts the full evaluation logic in the background to generate the submission file.
    """
    background_tasks.add_task(run_batch_job)
    return {"message": "Batch processing started in background. Check console for progress."}

# --- Entry Point ---
if __name__ == "__main__":
    print("🖥️ Starting API Server on Port 8080...")
    uvicorn.run("api.main:app", host="0.0.0.0", port=8080, reload=True)