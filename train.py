import pandas as pd
from reasoning.engine import check_consistency, set_training_mode
from sklearn.metrics import accuracy_score, classification_report
from tqdm import tqdm
import time

def train_and_evaluate():
    """
    Training / Calibration Script.
    Runs the consistency engine against the labeled training set ('data/train.csv').
    """
    print("🚀 Starting Logic Verification (Training Phase - HEURISTIC MODE)...")
    
    # Enable Training Mode: Disables LLM for deterministic, fast logic verification
    set_training_mode(True)
    
    # Step 1: Load Dataset
    try:
        df = pd.read_csv("data/train.csv")
    except FileNotFoundError:
        print("❌ Error: data/train.csv not found.")
        return

    print(f"📊 Loaded {len(df)} samples for verification.")

    predictions = []
    ground_truth = []
    
    # Step 2: Iterate and Verify
    for index, row in tqdm(df.iterrows(), total=len(df)):
        backstory = str(row['content'])
        
        # Parse Ground Truth Label (Handle strings like 'Consistent', 'True', '1')
        raw_label = str(row['label']).strip().lower()
        if raw_label in ['1', 'consistent', 'true']:
            true_label = 1
        else:
            true_label = 0
        
        # Run Consistency Check
        try:
            pred, rationale = check_consistency(backstory)
        except Exception as e:
            print(f"⚠️ Error on row {index}: {e}")
            pred = 0 # Default to Contradict on error
            
        predictions.append(pred)
        ground_truth.append(true_label)
        
        # Debugging: Verbose Mismatch Logging
        if pred != true_label:
            status = "Consistent" if true_label == 1 else "Contradict"
            if index < 15: # Limit output to first 15 errors
                print(f"\n❌ MISMATCH Row {index}: Expected {status}, Got {pred}")
                print(f"   Claim: {backstory[:150]}...")
                print(f"   Rationale: {rationale}\n")
            
        # Minimal sleep to yield CPU in tight loops
        time.sleep(0.01)

    # Step 3: Compute Metrics
    acc = accuracy_score(ground_truth, predictions)
    print("\n" + "="*40)
    print(f"🏆 FINAL ACCURACY: {acc * 100:.2f}%")
    print("="*40)
    
    print("\nClassification Report:")
    print(classification_report(ground_truth, predictions, target_names=["Contradict", "Consistent"]))

if __name__ == "__main__":
    train_and_evaluate()