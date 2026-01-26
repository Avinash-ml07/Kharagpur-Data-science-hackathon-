# Narrative Consistency Checker 📚🔍
### Kharagpur Data Science Hackathon 2025

A sophisticated AI-powered system designed to validate character backstories against the canonical text of novels. This tool uses **Google Gemini 2.0 Flash** for reasoning and a **Vector Retrieval System** (Pathway-ready) to cross-reference claims with the original plot.

---

## 🚀 Features

*   **Automated Claim Decomposition**: Breaks down complex user backstories into atomic, verifiable facts using LLMs.
*   **Context-Aware Retrieval**: Searches the novel's text to find relevant chapters and paragraphs for each claim.
*   **Consistency Logic Engine**: Uses a Chain-of-Thought approach to determine if a claim contradicts the established timeline or facts.
*   **Batch Processing pipeline**: Tools for training (calibration) and testing (submission generation).
*   **FastAPI Orchestrator**: A central API server to manage the entire pipeline.
*   **Rate-Limit Handling**: Robust retry logic to handle Gemini API Free Tier limits.

---

## 🛠️ Tech Stack

*   **LLM Provider**: Google Gemini API (`gemini-2.0-flash`)
*   **Backend**: Python, FastAPI, Uvicorn
*   **Retrieval**: Custom Bridge (Simulating Pathway Vector Store)
*   **Data Processing**: Pandas, Scikit-learn
*   **Environment**: Conda / Python 3.12

---

## ⚡ Setup & Installation

### 1. Prerequisites
*   Python 3.10+
*   A Google Gemini API Key (Get it from [Google AI Studio](https://aistudio.google.com/))

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
Create a `.env` file in the root directory and add your API Key:
```bash
GEMINI_API_KEY=AIz...your_key_here...
```

---

## 🏃 Usage Guide

### 1. Start the System (The "One Click")
Launch the central API server. This handles the vector store and the reasoning engine.
```bash
python api/main.py
```
*   **Port 8080**: API Server
*   **Port 8000**: Ingestion Server (Mock/Pathway)

### 2. Single Query Demo
With the server running, you can test a single backstory:
```bash
curl -X POST "http://localhost:8080/analyze/single?backstory=Edmond%20Dantes%20was%20a%20coward."
```

### 3. Training & Calibration (Logic Verification)
Run this script to evaluate the system on `data/train.csv` and check the Accuracy score.
```bash
python train.py
```
*   **Output**: Accuracy %, Precision/Recall, and misclassified examples.
*   *Note*: Includes 15s delays to respect API rate limits.

### 4. Generate Submission (Hackathon Goal)
Run this script to process `data/test.csv` and generate the final `results.csv`.
```bash
python test.py
```
*   **Output**: A `results.csv` file ready for submission.

---

## 📂 File Structure

```
├── api/
│   └── main.py              # Central FastAPI Orchestrator
├── reasoning/
│   ├── engine.py            # Core Logic (Gemini Prompting & Verification)
│   └── __init__.py
├── retrieval/
│   ├── bridge.py            # Interface to Vector Store
│   └── __init__.py
├── ingestion/
│   └── ingest.py            # Vector Store / Mock Server
├── extraction/
│   └── timeline_processor.py # Data Preprocessing
├── data/
│   ├── train.csv            # Training Data (with labels)
│   ├── test.csv             # Test Data (no labels)
│   └── novels/              # Raw text files
├── requirements.txt         # Python Dependencies
├── train.py                 # Evaluation Script
├── test.py                  # Submission Generator Script
└── readme.md                # Documentation
```

## ⚠️ Important Note on Rate Limits
This project uses the **Gemini API Free Tier**.
*   You may encounter `429 Quota Exceeded` warnings.
*   The system has built-in **Retry Logic** (waiting 30s) and artificial delays (15s between rows) in `train.py` and `test.py` to handle this gracefully.
*   **Please be patient** when running batch scripts!

---
*Built for the Kharagpur Data Science Hackathon.*
