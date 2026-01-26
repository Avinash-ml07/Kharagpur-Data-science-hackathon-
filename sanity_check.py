import pandas as pd
from reasoning.engine import check_consistency
import time

print("🧪 Running Sanity Check on Test Data (First 5 rows)...")
try:
    df = pd.read_csv("data/test.csv").head(5)
    
    start_time = time.time()
    for index, row in df.iterrows():
        backstory = str(row['content']) # Verify this matches test.py logic (row['content'])
        pred, rationale = check_consistency(backstory)
        print(f"Row {index}: Pred={pred} | Rationale={rationale[:50]}...")
    
    end_time = time.time()
    duration = end_time - start_time
    print(f"⏱️ Processed 5 rows in {duration:.4f}s ({duration/5:.4f}s/row)")
    
    if duration < 1.0:
        print("✅ Speed Test Passed!")
    else:
        print("⚠️ Speed Test Warning: Too slow!")
        
except Exception as e:
    print(f"❌ Sanity Check Failed: {e}")
