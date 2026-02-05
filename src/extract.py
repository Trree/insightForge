from datetime import datetime
from typing import List, Dict
import pandas as pd
from sqlalchemy import create_engine, text
from src.config import config

def extract_daily_data(date: datetime) -> List[Dict]:
    """Extract message data for a specific date."""
    engine = create_engine(config.db_url)

    query = text("""
        SELECT
            m.message_id,
            m.message_text,
            m.message_tcreate,
            c.channel_name,
            k.keyword_name
        FROM message m
        LEFT JOIN channel c ON m.channel_id = c.channel_id
        LEFT JOIN keyword k ON m.keyword_id = k.keyword_id
        WHERE DATE(m.message_tcreate) = :date
            AND m.message_text IS NOT NULL
            AND m.message_text != ''
        ORDER BY m.message_tcreate
    """)

    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params={"date": date.date()})

    return df.to_dict('records')
