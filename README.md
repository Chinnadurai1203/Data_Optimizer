# Data Optimizer API
 
This project provides a FastAPI-based service to process, clean, and enrich input data using NLP and sentiment analysis.  
It supports metadata extraction (names, organizations, dates) with **spaCy** and sentiment analysis using **DistilBERT**.
 
---
 
## Features
1. **Data Cleaning** – Handles missing ratings and timestamps.
   **ratings** --> if not present then take an average ratings.
   **timestamps** --> if not present then replace with current timestamp.
2. **Metadata Extraction** – Extracts entities (Names, ORGs, Dates) via spaCy.
3. **Sentiment Analysis** –  `distilbert-base-uncased-finetuned-sst-2-english` from transformer.
4. **Asset ID Assignment** – Generates unique IDs for each processed record.
5. **Secure Retrieval** – Provides API key–protected endpoint to fetch refined data.
6. **Simulated External Storage** – Saves final JSON output to `.blob` file.
 
---
 
## Installation
 
Clone the repo and install dependencies:
 
```bash
pip install -r requirements.txt
 
```
 
---
 
##  Running the Server
 
Start the FastAPI app:
 
```bash
uvicorn data_optimizer:app --reload
```
 
API will be available at:  
 http://127.0.0.1:8000
 
---
 
## Generated Files
- `input_data.json` – Raw recieved values
- `cleaned_data.json` – After cleaning missing values  
- `metadata.json` – Extracted entities  
- `refined_data.json` – With Sensitive information sentiment & asset IDs  
- `log.json` – Log for entire process  
- `*batch_id*_refined.blob` – Stored in actual azure blob storage
 
---
 
## API Endpoints
 
### 1. Optimize Data
**POST** `/optimize`  
Process and enrich input data.
 
Example Input:
```json
[
  {
    "text": "John works at Google.",
    "rating": 5
  },
  {
    "text": "The meeting is scheduled for tomorrow."
  }
]
```
 
Response:
```json
{
  "msg": "Data processed and saved",
  "count": 2
}
```
 
---
 
### 2. Retrieve Refined Data
**GET** `/retrieve`  
Requires API Key in header.
 
Headers:
```
api_key: mysecretkey
```
 
Response:
```json
[
  {
    "text": "John works at Google.",
    "rating": 5,
    "timestamp": "2025-08-26T10:00:00Z",
    "sentiment": "POSITIVE",
    "asset_id": "asset_001"
  }
]
```
 
---
 
## Tech Stack
- **FastAPI** – API framework
- **Uvicorn** – ASGI server
- **pandas** – Data cleaning
- **spaCy** – Named Entity Recognition (NER)
- **Transformers** – Pretrained BERT models
- **PyTorch** – Backend for transformers
- **python-dotenv** – Credentials access
- **azure-storage-blob** – Blob files
- **azure-identity** – To generate access credentials
 
 
---
 
##  Testing
 
Run with `curl` or Postman:
 
```bash
curl -X POST "http://127.0.0.1:8000/optimize" -H "Content-Type: application/json" -d '[{"text":"I love Python!"}]'
```
 
Retrieve data:
 
```bash
curl -X GET "http://127.0.0.1:8000/retrieve" -H "api_key: mysecretkey"
```
 
---