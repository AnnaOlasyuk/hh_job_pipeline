import os
import glob
import json
import requests
from dotenv import load_dotenv

load_dotenv()

def send_telegram():
    # 1. Находим последний JSON
    files = glob.glob('data/raw/hh_vacancies_final_*.json')
    if not files:
        print("❌ JSON не найден. Сначала запусти extract.py")
        return
    
    latest_file = max(files, key=os.path.getctime)
    print(f"📂 Берем данные из: {latest_file}")
    
    with open(latest_file, 'r', encoding='utf-8') as f:
        vacancies = json.load(f)

    # 2. Формируем сообщение (только 5 последних вакансий)
    text = "🔥 <b>Свежие вакансии Data Engineer (СПб)</b>\n\n"
    for v in vacancies[:5]:
        name = v.get("name")
        company = v.get("employer", {}).get("name", "Не указана")
        url = v.get("alternate_url")
        exp = v.get("experience", {}).get("name", "")
        
        text += f"👨‍💻 <b>{name}</b>\n🏢 {company}\n💼 Опыт: {exp}\n<a href='{url}'>Ссылка</a>\n\n"

    # 3. Отправляем напрямую через Cloudflare Worker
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
    
    print(f"Отправляем через Worker: {api_url}")
    
    try:
        # Без прокси, напрямую
        response = requests.post(api_url, json=payload, timeout=20)
        
        if response.status_code == 200:
            print("✅ Сообщение в Telegram отправлено!")
        else:
            print(f"❌ Ошибка Telegram: {response.text}")
            
    except Exception as e:
        print(f"❌ Ошибка при отправке: {e}")

if __name__ == "__main__":
    send_telegram()