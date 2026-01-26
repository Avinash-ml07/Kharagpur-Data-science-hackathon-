import json
import os

def process_novel(input_path, output_path):
    """
    Reads a novel text file and converts it into a JSONL format for ingestion.
    """
    print(f"Reading from {input_path}...")
    if not os.path.exists(input_path):
        print(f"Warning: {input_path} does not exist.")
        return

    try:
        with open(input_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        
        # Simple chunking by paragraphs for now
        paragraphs = text.split('\n\n')
        data = []
        for i, p in enumerate(paragraphs):
            if p.strip():
                entry = {
                    "text": p.strip(),
                    "metadata": {"source": input_path, "chunk_id": i}
                }
                data.append(entry)
                
        with open(output_path, 'w', encoding='utf-8') as f:
            for entry in data:
                f.write(json.dumps(entry) + '\n')
        print(f"Processed {len(data)} chunks to {output_path}")
    except Exception as e:
        print(f"Error processing novel: {e}")