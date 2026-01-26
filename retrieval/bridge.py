import requests

PATHWAY_HOST = "http://localhost:8000"

def get_evidence(query, k=5):
    """
    Retrieves evidence from the Pathway vector store or mock server.
    """
    url = f"{PATHWAY_HOST}/v1/retrieve"
    try:
        response = requests.post(url, json={"query": query, "k": k})
        if response.status_code == 200:
            docs = response.json()
            # Combine distinct chunks
            return "\n---\n".join([d.get('text', '') for d in docs])
        else:
            print(f"⚠️ Retrieval Error: {response.status_code}")
            return ""
    except Exception as e:
        # Fail silently or log in checking code
        print(f"⚠️ Connection failed to {url}: {e}")
        return ""