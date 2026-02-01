# Multi-Agent Legal System (Czech & Arabic)

This project implements a **Multi-Agent AI Architecture** based on the [Google Cloud Coordinator-Specialist Pattern](https://docs.cloud.google.com/architecture/multiagent-ai-system). It orchestrates specialized AI agents to handle complex legal queries in multiple languages (Czech & Arabic).

## 🏗 System Architecture

The system follows a **Dispatcher-Specialist** design where a central "Coordinator Agent" analyzes user intent and routes tasks to domain-specific sub-agents.

### 1. Coordinator Agent (The "Dispatcher")
- **Role:** Entry point for all user queries.
- **Logic:** Uses an **Intent Detection Layer** (currently Regex/Heuristic in `main.py`, scalable to BERT/LLM) to classify requests:
  - `IS_CZECH_LAW` → Routes to **Czech Legal Specialist**.
  - `IS_ARABIC_LAW` → Routes to **Arabic Legal Specialist**.
  - `IS_GENERAL_QA` → Routes to Generalist Model.

### 2. Specialist Agents
- **Czech Legal Specialist:** 
  - Equipped with RAG tools connected to Czech Civil Code (OZ) and Case Law.
  - *Context:* Pre-loaded with system prompts specific to EU/Czech jurisprudence.
- **Arabic Legal Specialist (based on [ai-legal-agent-arabic](https://github.com/Pythonation/ai-legal-agent-arabic)):**
  - Specialized in handling RTL (Right-to-Left) text formatting.
  - Adjusted for specific legal terminology in Arabic jurisdictions.

### 3. Data Ingestion Layer (`ingest.py`)
- **Semantic Chunking:** Splits legal texts into semantic articles rather than arbitrary tokens to preserve legal context.
- **Vector Store:** Planned integration with **PostgreSQL (pgvector)** to serve as the long-term memory for the Specialist Agents.

## 🚀 How It Works
1. **User Input:** "Jaké jsou podmínky rozvodu?"
2. **Coordinator:** Detects Language=`cs` + Domain=`Legal`.
3. **Routing:** Dispatches payload to `CzechSpecialist`.
4. **Execution:** Specialist retrieves context (RAG) and generates a cited response.
5. **Response:** Coordinator formats the final output for the user.

## 🛠 Tech Stack
- **Orchestration:** Python (FastAPI) acting as the Agent Control Plane.
- **Inference:** Multi-model support (Sonar-Pro / GPT-4o) via API.
- **Memory:** PostgreSQL (pgvector) for document embeddings.
