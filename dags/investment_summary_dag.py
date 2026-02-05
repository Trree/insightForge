from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys
sys.path.insert(0, '/root/workspace/insightForge')

from src.extract import extract_daily_data
from src.transform import transform_to_prompt
from src.llm import call_llm
from src.validate import validate_summary
from src.load import load_summary
from src.config import config

def run_etl(**context):
    """Main ETL pipeline."""
    execution_date = context['execution_date']

    # Extract
    data = extract_daily_data(execution_date)
    if not data:
        print(f"No data found for {execution_date.date()}")
        return

    # Transform
    prompt = transform_to_prompt(data)

    # LLM
    summary, token_usage = call_llm(prompt)

    # Validate
    validate_summary(summary)

    # Load
    load_summary(execution_date, summary, config.LLM_MODEL, token_usage)

    print(f"Successfully processed {len(data)} records for {execution_date.date()}")

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'investment_daily_summary',
    default_args=default_args,
    description='Daily investment data summarization',
    schedule_interval='0 2 * * *',  # Run at 2 AM daily
    catchup=False,
    tags=['investment', 'etl'],
)

etl_task = PythonOperator(
    task_id='run_etl',
    python_callable=run_etl,
    dag=dag,
)
