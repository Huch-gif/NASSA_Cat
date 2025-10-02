import telebot
import os
import random
import time
from PIL import Image
from io import BytesIO
from config import BOT_TOKEN

STARS_DIR = "star"  # ✅ Обновлено: новое имя папки

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(
        message,
        "🌌 Привет! Я NASSA_Cat!\n"
        "Я отправляю случайные космические фото из моей локальной коллекции.\n"
        "Напиши /space, чтобы увидеть Вселенную!"
    )

@bot.message_handler(commands=['space'])
def send_space_image(message):
    try:
        if not os.path.exists(STARS_DIR):
            bot.send_message(message.chat.id, "❌ Папка 'star' не найдена!")
            return

        image_extensions = ('.jpg', '.jpeg', '.png', '.gif')
        image_files = [
            f for f in os.listdir(STARS_DIR)
            if os.path.isfile(os.path.join(STARS_DIR, f)) and f.lower().endswith(image_extensions)
        ]

        if not image_files:
            bot.send_message(message.chat.id, "😿 В папке 'star' нет изображений.")
            return

        chosen_image = random.choice(image_files)
        image_path = os.path.join(STARS_DIR, chosen_image)

        base_name = os.path.splitext(chosen_image)[0]
        txt_path = os.path.join(STARS_DIR, base_name + ".txt")

        title = base_name
        explanation = "Описание отсутствует."

        if os.path.exists(txt_path):
            try:
                with open(txt_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    if lines:
                        title = lines[0].strip() or base_name
                        explanation = ''.join(lines[1:]).strip() or "Описание отсутствует."
            except Exception as e:
                explanation = f"Ошибка чтения описания: {str(e)}"

        full_caption = f"🔭 {title}\n\n📝 {explanation}"
        if len(full_caption) > 1024:
            full_caption = full_caption[:1021] + "..."

        # 🖼 Открываем изображение и обрабатываем прозрачность
        with Image.open(image_path) as img:
            if img.mode in ("RGBA", "LA"):
                background = Image.new("RGB", img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[-1])
                img = background

            # Масштабируем до 1280x720
            width, height = img.size
            ratio = min(1280 / width, 720 / height)
            new_size = (int(width * ratio), int(height * ratio))
            resized_img = img.resize(new_size, Image.LANCZOS)

            img_byte_arr = BytesIO()
            resized_img.save(img_byte_arr, format='JPEG', quality=75, optimize=True)
            img_byte_arr.seek(0)

        bot.send_photo(message.chat.id, img_byte_arr, caption=full_caption)
        time.sleep(2)

    except Exception as e:
        bot.send_message(message.chat.id, f"💥 Ошибка при отправке фото: {str(e)}")
        print(f"Ошибка при отправке фото: {e}")

if __name__ == '__main__':
    if not BOT_TOKEN:
        print("❌ ОШИБКА: BOT_TOKEN не найден в .env файле!")
        print("Создайте файл .env в корне проекта и добавьте строку:")
        print("BOT_TOKEN=ВАШ_ТОКЕН_ОТ_BOTFATHER")
        exit(1)

    print("🚀 NASSA_Cat запущен. Ожидание команд...")
    bot.polling(none_stop=True)