from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys

# Добавляем путь к скриптам
sys.path.append('/opt/airflow/src')

from extract import extract_hh_vacancies
from send_email import send_digest
from send_telegram import send_telegram

default_args = {
    'owner': 'Anna',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'hh_daily_digest',
    default_args=default_args,
    description='Ежедневный дайджест вакансий hh.ru',
    schedule_interval='@daily',  # Каждый день (в полночь)
    start_date=datetime(2026, 11, 1),
    catchup=False,
    tags=['hh', 'telegram', 'email', 'portfolio'],
) as dag:

    # Задача 1: Сбор данных
    extract_task = PythonOperator(
        task_id='extract_vacancies',
        python_callable=extract_hh_vacancies,
    )

    # Задача 2: Отправка на почту
    email_task = PythonOperator(
        task_id='send_email',
        python_callable=send_digest,
    )

    # Задача 3: Отправка в Телеграм
    telegram_task = PythonOperator(
        task_id='send_telegram',
        python_callable=send_telegram,
    )

    # Порядок: Сначала сбор, потом отправка (почта и телега параллельно)
    extract_task >> [email_task, telegram_task]