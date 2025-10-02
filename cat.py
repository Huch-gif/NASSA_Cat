import logging
import random
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# 🔐 Импортируем токены из config.py
try:
    from config import TELEGRAM_BOT_TOKEN, THE_CAT_API_KEY
    print("✅ Токены успешно загружены из config.py")
except Exception as e:
    print(f"❌ ОШИБКА: Не удалось импортировать токены из config.py\n{e}")
    exit(1)

# ⚙️ Логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 📝 Формат описания породы
def format_breed_info(breed):
    life_span = breed.get("life_span", "?") + " лет"
    indoor_text = "✅ Подходит для квартиры" if breed.get("indoor", 0) == 1 else "⚠️ Нужен простор / улица"

    return (
        f"🐾 <b>{breed.get('name', 'Неизвестная порода')}</b>\n\n"
        f"<i>{breed.get('description', 'Описание отсутствует.')}</i>\n\n"
        f"⭐ Адаптивность: {breed.get('adaptability', '?')}/5\n"
        f"❤️ Ласковость: {breed.get('affection_level', '?')}/5\n"
        f"🧒 Для детей: {breed.get('child_friendly', '?')}/5\n"
        f"🐶 Для собак: {breed.get('dog_friendly', '?')}/5\n"
        f"⚡ Энергия: {breed.get('energy_level', '?')}/5\n"
        f"🧼 Уход: {breed.get('grooming', '?')}/5\n"
        f"🧠 Интеллект: {breed.get('intelligence', '?')}/5\n"
        f"🏠 {indoor_text}\n"
        f"📅 Жизнь: {life_span}\n"
        f"🎭 Характер: {breed.get('temperament', 'Не указан')}"
    )

# 🖼️ Запасные фото (если API не ответит)
BACKUP_IMAGES = [
    "https://klike.net/uploads/posts/2022-01/1642658859_1.jpg",
    "https://cdn2.thecatapi.com/images/1ur.png",
    "https://cdn2.thecatapi.com/images/drk.jpg",
    "https://cs1.livemaster.ru/storage/8a/5a/11854588/2020/03/14/17/41/28/kotiki--kotik-kotiki--kotik-kotiki--kotik-.jpg"
]

# 🐱 Команда /cat
async def send_cat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = "https://api.thecatapi.com/v1/images/search?size=med&mime_types=jpg&format=json&has_breeds=true&order=RANDOM&limit=1"
    headers = {"x-api-key": THE_CAT_API_KEY}

    try:
        response = requests.get(url, headers=headers, timeout=8)
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                cat_data = data[0]
                image_url = cat_data.get("url", "")
                breeds = cat_data.get("breeds", [])

                if breeds:
                    breed = breeds[0]
                    caption = format_breed_info(breed)
                else:
                    facts = [
                        "Коты спят 70% жизни — завидная работа!",
                        "У котов отпечаток носа, как у людей.",
                        "Коты не чувствуют сладкий вкус.",
                        "Самый богатый кот — Томмасо ($13 млн).",
                        "Коты могут издавать более 100 звуков."
                    ]
                    caption = "Вот тебе котик! 🐈‍⬛\n\n" + random.choice(facts)

                await update.message.reply_photo(photo=image_url, caption=caption, parse_mode="HTML")
                return
    except Exception as e:
        logger.warning(f"Ошибка при запросе к TheCatAPI: {e}")
        print(f"⚠️ TheCatAPI временно недоступен: {e}")

    # Резервный вариант
    image_url = random.choice(BACKUP_IMAGES)
    caption = "Вот тебе котик из запаса! 🐱❤️\n\nПопробуй позже — возможно, API временно недоступно."
    await update.message.reply_photo(photo=image_url, caption=caption)

# 🚀 Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! 🐱 Я Nassa_Cat_bot!\n"
        "Напиши /cat — и я пришлю тебе случайного котика с описанием породы!"
    )

# 🧩 Запуск
def main():
    try:
        print("🚀 Запускаем бота...")
        application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("cat", send_cat))
        logger.info("✅ Бот успешно инициализирован!")
        print("🟢 Бот запущен! Открой Telegram и напиши ему /start")
        application.run_polling()
    except Exception as e:
        print(f"❌ ОШИБКА запуска: {e}")
        print("👉 Проверь TOKEN в config.py и подключение к интернету")

if __name__ == "__main__":
    main()