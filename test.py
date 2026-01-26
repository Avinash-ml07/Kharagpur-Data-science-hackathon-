import pandas as pd
from reasoning.engine import check_consistency
from tqdm import tqdm
import os
import time

def generate_submission():
    """
    Submission Generator Script.
    Reads 'data/test.csv', runs the consistency checks, and produces 'results.csv'.
    """
    print("🚀 Starting Submission Generation (Test Phase)...")
    
    # Step 1: Load Test Data
    try:
        df = pd.read_csv("data/test.csv")
    except FileNotFoundError:
        print("❌ Error: data/test.csv not found.")
        return

    print(f"📊 Loaded {len(df)} samples for processing.")

    results = []
    
    # Step 2: Process Rows
    for index, row in tqdm(df.iterrows(), total=len(df)):
        # Extract ID and Backstory
        story_id = row.get('id', index) 
        backstory = str(row['content'])
        
        try:
            # Run the Logic Engine (Uses LLM by default here)
            pred, rationale = check_consistency(backstory)
        except Exception as e:
            print(f"⚠️ Error on row {index}: {e}")
            pred = 0 # Fallback to Contradict (Strict Default) on failure
            rationale = f"Error during processing: {e}"
            
        results.append({
            "story_id": story_id,
            "prediction": pred,
            "rationale": rationale
        })
        
        # Rate Limit Protection: Reduced for local heuristic run
        time.sleep(0.1)

    # Step 3: Save Output
    output_file = "results.csv"
    pd.DataFrame(results).to_csv(output_file, index=False)
    
    print("\n" + "="*40)
    print(f"✅ Done! Saved to {output_file}")
    print("="*40)

if __name__ == "__main__":
    generate_submission()