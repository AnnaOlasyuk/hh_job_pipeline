import os
import glob
import json
import requests
import logging
from dotenv import load_dotenv

load_dotenv()

# Настройка логирования (как в первом проекте)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

def send_telegram():
    # 1. Находим последний JSON
    files = glob.glob('data/raw/hh_vacancies_final_*.json')
    if not files:
        logger.error("❌ JSON не найден. Сначала запусти extract.py")
        return
    
    latest_file = max(files, key=os.path.getctime)
    logger.info(f"📂 Берем данные из: {latest_file}")
    
    with open(latest_file, 'r', encoding='utf-8') as f:
        vacancies = json.load(f)

    # 2. Формируем сообщение (только 5 последних вакансий)
    text = "🔥 <b>Свежие вакансии Data Engineer (СПб)</b>\n\n"
    for v in vacancies[:100]:
        name = v.get("name")
        company = v.get("employer", {}).get("name", "Не указана")
        url = v.get("alternate_url")
        exp = v.get("experience", {}).get("name", "")
        
        text += f"👨‍💻 <b>{name}</b>\n🏢 {company}\n💼 Опыт: {exp}\n<a href='{url}'>Ссылка</a>\n\n"

    # 3. Отправляем через Cloudflare Worker
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    
    worker_url = "https://frosty-sound-a4fb.annytattoo5608new.workers.dev"
    api_url = f"{worker_url}/bot{token}/sendMessage"
    
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    
    logger.info(f"Отправляем через Worker: {api_url}")
    
    try:
        response = requests.post(api_url, json=payload, timeout=20)
        
        if response.status_code == 200:
            logger.info("✅ Сообщение в Telegram отправлено!")
        else:
            logger.error(f"❌ Ошибка Telegram: {response.text}")
            
    except Exception as e:
        logger.error(f"❌ Ошибка при отправке: {e}")

if __name__ == "__main__":
    send_telegram()