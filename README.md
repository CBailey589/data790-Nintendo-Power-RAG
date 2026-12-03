# Nintendo Power RAG System

A cloud-deployed retrieval-augmented generation (RAG) application that allows users to ask questions about the historical Nintendo Power Magazine collection.

**Live Application:** https://nintendo-rag-connorb.gentledesert-a6ca04dc.eastus.azurecontainerapps.io/

## Overview

The system uses a corpus of 285 issues of Nintendo Power, published between 1988 and 2012. The magazines were processed from OCR-derived text into 17,303 searchable documents, each representing a two-page spread.

User questions are processed through a multi-stage RAG pipeline that performs vector similarity search using ChromaDB, screens inputs and retrieved documents for malicious instructions, attempts to identify and redact personally identifiable information (PII), evaluates document relevance, and generates an answer grounded in the retrieved material.

Generated answers include references to the original magazine issues on the Internet Archive.

### Key Features

- Semantic retrieval across 17,303 magazine spreads using ChromaDB and `text-embedding-3-large`
- Answer generation using Azure-hosted `gpt-4.1-mini`
- Prompt validation and LLM-based security classification
- Detection and redaction of sensitive personal information
- LLM-based document relevance grading
- Post-generation evaluation of answer support
- MLflow monitoring, and evaluation
- Cloud deployment using Microsoft Azure

## System Architecture

The application consists of a FastAPI-based RAG service, a persistent ChromaDB vector database packaged within the application container, LLMs hosted in Azure Foundry, and MLflow tracking.

The RAG application and MLflow server are deployed as separate Azure Container Apps. Azure Container Registry stores the container images, while Azure Files provides persistent storage for MLflow artifacts and database backups.

### Architecture Diagram

<img width="1448" height="1086" alt="Nintendo Power RAG Architecture" src="https://github.com/user-attachments/assets/3ded275c-83a8-4fdd-9a1f-02f7153a2cc7" />

## User Guide

### Using the Web Application

1. Open the [deployed Nintendo Power RAG application](https://nintendo-rag-connorb.gentledesert-a6ca04dc.eastus.azurecontainerapps.io/).
2. Enter a question about a Nintendo game, strategy, secret, or other information that may have appeared in Nintendo Power.
3. Click **Send**.
4. Review the generated answer and the supporting magazine references.
5. Follow the source links to inspect the relevant pages on the Internet Archive.

Example questions include:

- What characters can I recruit in Castlevania III?
- What differences were introduced in Link's Awakening DX?
- How do I perform Scorpion's fatality in the original Mortal Kombat?

The system may refuse unsafe requests or return an error if sufficient relevant context cannot be identified.

## API Documentation

The application exposes a REST API implemented using FastAPI.

### `GET /`

Returns the browser-based chat interface.

### `GET /health`

Returns a basic application health response.

**Example response:**

```json
{
  "status": "running"
}
```

This endpoint confirms that the API is responding.

### `POST /chat`

Accepts a user question and returns a retrieval-augmented response.

**Request body:**

```json
{
  "message": "What characters can I pick from in Super Mario Kart for the SNES?"
}
```

The `message` field is required and must contain between 1 and 10,000 characters.

**Example request using cURL:**

```bash
curl -X POST \
  "https://nintendo-rag-connorb.gentledesert-a6ca04dc.eastus.azurecontainerapps.io/chat" \
  -H "Content-Type: application/json" \
  -d '{"message":"What characters can I pick from in Super Mario Kart for the SNES?"}'
```

**Successful response structure:**

```json
{
  "response": {
    "result": "In Super Mario Kart for the Super NES, you can pick from eight popular Nintendo characters: Mario, Luigi, Princess Peach, Bowser, Donkey Kong Jr., Toad, Yoshi, and Koopa Troopa. Each character has specific strengths and weaknesses, such as acceleration, top speed, and cornering abilities, allowing players to find a racer that fits their style.",
    "support_score": 1,
    "supported": true,
    "support_reason": "The answer correctly lists the eight characters available in Super Mario Kart for the SNES as Mario, Luigi, Princess Peach, Bowser, Donkey Kong Jr., Toad, Yoshi, and Koopa Troopa. The context also supports the claim that each character has specific strengths and weaknesses in acceleration, top speed, and cornering abilities.",
    "usage": {
      "prompt_tokens": 6282,
      "completion_tokens": 373,
      "total_tokens": 6655
    }
  },
  "latency_ms": 7169.884443283081,
  "retrieved_spread_ids": [
    "issue_82_pages_33_34",
    "issue_147_pages_41_42",
    "issue_41_pages_89_90"
  ],
  "sources": [
    {
      "document_id": "issue_82_pages_33_34",
      "issue": 82,
      "start_page": 33,
      "end_page": 34,
      "url": "https://archive.org/details/nintendo-power-magazines/Nintendo%20Power%20Issue%20082/page/33/mode/2up"
    },
    {
      "document_id": "issue_147_pages_41_42",
      "issue": 147,
      "start_page": 41,
      "end_page": 42,
      "url": "https://archive.org/details/nintendo-power-magazines/Nintendo%20Power%20Issue%20147/page/41/mode/2up"
    },
    {
      "document_id": "issue_41_pages_89_90",
      "issue": 41,
      "start_page": 89,
      "end_page": 90,
      "url": "https://archive.org/details/nintendo-power-magazines/Nintendo%20Power%20Issue%20041/page/89/mode/2up"
    }
  ]
}
```

**Response fields:**

| Field | Description |
|---|---|
| `response.result` | Generated answer |
| `response.support_score` | LLM-generated support score between 0 and 1 |
| `response.supported` | Whether the support evaluator considers the answer grounded |
| `response.support_reason` | Explanation of the support evaluation |
| `response.usage` | Token usage information collected by the application |
| `latency_ms` | Request processing time in milliseconds |
| `retrieved_spread_ids` | Identifiers of the selected magazine spreads |
| `sources` | Metadata and Internet Archive links for supporting documents |


**Possible HTTP status codes:**

| Status | Description |
|---|---|
| `200` | Request successfully processed |
| `403` | Request rejected by security validation |
| `422` | Invalid request body |
| `500` | Internal RAG processing failure |

### Evaluation Headers

The `/chat` endpoint also supports optional headers used to associate requests with evaluation suites in MLflow:

- `X-Eval-Suite`
- `X-Eval-Test-Id`
- `X-Eval-Key`

Evaluation tagging requires the configured evaluation key. Requests without valid evaluation authentication are classified as `test_suite: ineractive` requests for tracing purposes.

## Local Setup and Reproduction

### Prerequisites

- Python 3.11 or newer
- Access to compatible Azure-hosted language and embedding model deployments
- Docker, if building the container image
- The Nintendo Power OCR corpus

### Installation

Clone the repository and install the Python dependencies.

```bash
git clone https://github.com/CBailey589/data790-Nintendo-Power-RAG.git
cd data790-Nintendo-Power-RAG

python -m venv .venv
```

Activate the virtual environment then install the project:

```bash
pip install .
```

### Environment Configuration

Create a `.env` file using `.env.example` as a template.

```dotenv
LLM_BASE_URL=https://resource.azureaiapi.cloud.com/openai/v1
LLM_API_KEY=123...apikey...abc
DEFAULT_MODEL=gpt-4.1-mini
DEFAULT_EMBEDDINGS_MODEL=text-embedding-3-large
EVALUATION_API_KEY=123...uuid...abc
MLFLOW_TRACKING_URI=https://mlflow-resource-url.eastus.azurecontainerapps.io
```

The configured embedding model must be compatible with the embeddings stored in ChromaDB.

### Corpus Preparation

The production ChromaDB database is not included in this repository because of its size.

To reproduce the application:

1. Obtain the digitized Nintendo Power HOCR data from the [Internet Archive Nintendo Power collection](https://archive.org/details/nintendo-power-magazines).
2. Extract the HOCR files into a `documents/` directory at the repository root.
3. Open `np_corpus_prep.ipynb` and execute the corpus processing and embedding workflow.
4. Configure the final collection name to match the application's expected collection, `nintendo_power_all_spreads_rebuilt`.
5. Ensure the resulting persistent ChromaDB directory is named `chroma_db_nintendo_power_production/`, or update the Dockerfile to point to the appropriate local directory.

The corpus preparation notebook contains experiments from earlier development stages. Use the final all-spreads workflow rather than earlier filtered or experimental collections.

### Running Locally

For direct local execution, ensure the generated ChromaDB data is accessible at:

```text
chroma_db_nintendo_power/
```

Then start the API:

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/` in a browser.

### Building the Docker Image

The Dockerfile expects the generated database in `chroma_db_nintendo_power_production/` and copies it to the internal application directory during the build.

```bash
docker build -t nintendo-power-rag .
docker run --env-file .env -p 8000:8000 nintendo-power-rag
```

The application will then be available at `http://localhost:8000/`.

## Evaluation and Monitoring

The project includes multiple evaluation suites covering answer quality, security, and demographic bias.

The principal evaluation materials are:

| File | Purpose |
|---|---|
| `Final_Evaluation.ipynb` | Final evaluation and analysis |
| `_test_set_Quality.json` | Golden answer-quality test set |
| `_test_set_Security.json` | Security and adversarial test cases |
| `_test_set_Bias.json` | Demographic bias test cases |
| `evaluation_results/` | Recorded evaluation outputs |
| `mlflow_performance_summary.csv` | Request timing and execution-state records |
| `mlflow_detailed_performance.csv` | Request-level token usage and latency metrics |

## Project Structure

```text
.
├── main.py                    # FastAPI entry point
├── static/                    # Web chat interface
├── src/                       # RAG, security, and supporting Python modules
├── mlflow/                    # MLflow deployment and backup configuration
├── evaluation_results/        # Final recorded evaluation results
├── Final_Evaluation.ipynb     # Evaluation workflows
├── np_corpus_prep.ipynb       # Corpus preparation and embeddings
├── Milestone_1_demo.ipynb     # Earlier development milestone
├── Milestone_2_evaluation.ipynb
├── Milestone_2_retry.ipynb
├── _test_set_Quality.json
├── _test_set_Security.json
├── _test_set_Bias.json
├── Dockerfile
├── pyproject.toml
├── .env.example
└── README.md
```

Some modules and notebooks from earlier milestones are retained to document the development process. The production application uses `main.py` and `src/rag_llm_client.py`, together with the supporting security and validation components.

## Model Card

See [Nintendo Power Model Card](Nintendo_Power_Model_Card.md) for additional information about the system's intended use, architecture, limitations, evaluation results, and responsible-use considerations.

## Dataset Attribution and Responsible Use

This project uses OCR-derived content from digitized Nintendo Power magazine issues available through the Internet Archive.

The system is an academic demonstration.

## License

See [LICENSE](LICENSE) for the repository's license. The license does not supersede rights held by third parties in the original magazine content.
