from fastapi import FastAPI, HTTPException, Depends, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import uuid
import os
import json

from utils.data_cleaner import clean_data,process_data
from utils.file_manager import append_to_json
from utils.azure_blob import upload_json_to_azure
from utils.logger import log_batch
from time import time
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Data Optimization Microservice")

class InputData(BaseModel):
    text: str
    rating: Optional[float] = None
    timestamp: Optional[str] = None

RAW_DATA_PATH = os.getenv("RAW_DATA_PATH")
CLEANED_DATA_PATH = os.getenv("CLEANED_DATA_PATH")
LOG_PATH = os.getenv("LOG_PATH")
METADATA_PATH = os.getenv("METADATA_PATH")
MASKED_DATA_PATH = os.getenv("MASKED_DATA_PATH")
API_KEY = os.getenv("API_KEY")
RATE_LIMIT = int(os.getenv("RATE_LIMIT"))

# ---------- Optimize Endpoint ----------
@app.post("/optimize")
async def optimize(data: List[InputData]):
    if not data:
        raise HTTPException(status_code=400, detail="No input data provided")
    try:
        raw_data = [item.dict() for item in data]
        
        batch_id = str(uuid.uuid4())

        # Using Pandas for data cleaning
        cleaned_df = clean_data(raw_data)

        # Using NLP and DistilBERT for metadata extraction and masking
        metadata, masked_metadata = process_data(cleaned_df)

        # Save raw, cleaned, metadata, and masked data to local JSON files
        append_to_json(raw_data, RAW_DATA_PATH, batch_id=batch_id)
        append_to_json(cleaned_df, CLEANED_DATA_PATH, batch_id=batch_id)
        append_to_json(metadata, METADATA_PATH, batch_id=batch_id)
        append_to_json(masked_metadata, MASKED_DATA_PATH, batch_id=batch_id)

        # Upload Refined data to Azure Blob Storage
        blob_url,blob_name = upload_json_to_azure(masked_metadata, batch_id, suffix="refined")

        # Log the operation
        log_batch(batch_id, RAW_DATA_PATH, CLEANED_DATA_PATH, METADATA_PATH,MASKED_DATA_PATH,blob_url,blob_name, len(raw_data), "success", LOG_PATH)

        return {
            "status": "success",
            "message": "Data cleaned and saved",
            "batch_id": batch_id,
            "blob_url": blob_url,
            "records": len(raw_data)
        }
    except Exception as e:
        log_batch(batch_id, RAW_DATA_PATH, CLEANED_DATA_PATH, METADATA_PATH,MASKED_DATA_PATH,None,None,len(raw_data), f"error: {str(e)}", LOG_PATH)
        raise HTTPException(status_code=500, detail=str(e))


# ---------- API Key Verification ----------
async def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

# ---------- Rate Limiter ----------
request_counter = {}

async def rate_limiter(request: Request):
    client_ip = request.client.host
    current_time = time()

    if client_ip not in request_counter:
        request_counter[client_ip] = []

    # Remove timestamps older than 60 seconds
    request_counter[client_ip] = [
        t for t in request_counter[client_ip] if current_time - t < 60
    ]
    print("Check This",request_counter)

    if len(request_counter[client_ip]) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Too Many Requests")

    request_counter[client_ip].append(current_time)

# ---------- Retrieve Endpoint ----------
@app.get("/retrieve")
async def retrieve_data(include_logs: bool = True,api_key: str = Depends(verify_api_key),_=Depends(rate_limiter)):
    if not os.path.exists(LOG_PATH):
        raise HTTPException(status_code=404, detail="No log file found")

    with open(LOG_PATH, "r", encoding="utf-8") as f:
        try:
            logs = json.load(f)
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail="Invalid log file format")

    if not logs:
        raise HTTPException(status_code=404, detail="No log entries found")

    return JSONResponse(status_code=200,content=logs)

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
