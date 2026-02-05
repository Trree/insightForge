from datetime import datetime
from typing import Dict
from sqlalchemy import create_engine, text
from src.config import config
import json

def load_summary(date: datetime, summary: Dict, model_name: str, token_usage: int):
    """Load summary into database."""
    engine = create_engine(config.db_url)

    query = text("""
        INSERT INTO daily_summaries (date, summary_json, model_name, token_usage, created_at, updated_at)
        VALUES (:date, :summary_json, :model_name, :token_usage, :created_at, :updated_at)
        ON CONFLICT (date)
        DO UPDATE SET
            summary_json = EXCLUDED.summary_json,
            model_name = EXCLUDED.model_name,
            token_usage = EXCLUDED.token_usage,
            updated_at = EXCLUDED.updated_at
    """)

    with engine.connect() as conn:
        conn.execute(query, {
            "date": date.date(),
            "summary_json": json.dumps(summary, ensure_ascii=False),
            "model_name": model_name,
            "token_usage": token_usage,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        })
        conn.commit()
