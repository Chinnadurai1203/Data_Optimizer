import pandas as pd
from datetime import datetime
import spacy

def format_timestamp(ts):
    if pd.isna(ts):
        ts = datetime.utcnow()
    else:
        ts = pd.to_datetime(ts, utc=True)
    return ts.strftime("%Y-%m-%dT%H:%M:%SZ")

def clean_data(data: list) -> pd.DataFrame:
    df = pd.DataFrame(data)

    # Fill missing rating with mean
    if df['rating'].isnull().any():
        mean_rating = df['rating'].mean()
        df['rating'] = df['rating'].fillna(mean_rating)

    # Fill missing timestamp with current time in ISO 8601 format    
    df['timestamp'] = df['timestamp'].apply(format_timestamp)

    df['asset_id'] = [f"asset_{i:03d}" for i in range(1, len(df) + 1)]

    return df.to_dict(orient="records")

import spacy
from transformers import pipeline


def process_data(data, text_key="text"):
    # Load NLP models
    nlp = spacy.load("en_core_web_sm")
    sentiment_pipeline = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english", device=-1)

    metadata = []
    masked_data = []

    for item in data:
        text = item.get(text_key, "")

        doc = nlp(text)

        # Extract entities
        entities = [(ent.text, ent.label_) for ent in doc.ents]

        # Add sentiment
        sentiment = sentiment_pipeline(text)[0]['label']

        # Metadata
        new_meta = item.copy()
        new_meta["entities"] = entities
        new_meta["sentiment"] = sentiment
        metadata.append(new_meta)

        # Mask PERSON entities
        masked_text = text
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                masked_text = masked_text.replace(ent.text, "[MASKED]")

        new_masked = item.copy()
        new_masked[text_key] = masked_text
        new_masked["sentiment"] = sentiment
        masked_data.append(new_masked)

    return metadata, masked_data
