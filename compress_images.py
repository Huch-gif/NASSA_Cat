
# config.py — только для NASSA_Cat (офлайн-режим)
from dotenv import load_dotenv
import os

load_dotenv()
print("✅ .env загружен!")

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("❌ Не указан BOT_TOKEN в .env файле!")

# compress_images.py
from PIL import Image
import os

STARS_DIR = "star"
MAX_WIDTH = 800 # Максимальная ширина
MAX_HEIGHT = 600 # Максимальная высота


def resize_image(input_path, output_path):
    with Image.open(input_path) as img:
        # Получаем оригинальные размеры
        width, height = img.size

        # Если уже меньше — не трогаем
        if width <= MAX_WIDTH and height <= MAX_HEIGHT:
            return False

        # Масштабируем пропорционально
        ratio = min(MAX_WIDTH / width, MAX_HEIGHT / height)
        new_size = (int(width * ratio), int(height * ratio))

        # Изменяем размер
        resized_img = img.resize(new_size, Image.LANCZOS)

        # Сохраняем как JPG (сжатие)
        resized_img.save(output_path, 'JPEG', quality=85, optimize=True)
        return True


def main():
    if not os.path.exists(STARS_DIR):
        print(f"❌ Папка '{STARS_DIR}' не найдена!")
        return

    image_extensions = ('.jpg', '.jpeg', '.png', '.gif')
    image_files = [
        f for f in os.listdir(STARS_DIR)
        if f.lower().endswith(image_extensions)
    ]

    if not image_files:
        print("😿 Нет изображений для сжатия.")
        return

    print(f"Найдено {len(image_files)} изображений. Сжимаю...\n")

    for img_file in image_files:
        input_path = os.path.join(STARS_DIR, img_file)
        base_name = os.path.splitext(img_file)[0]
        output_path = os.path.join(STARS_DIR, base_name + ".jpg")  # Сохраняем как JPG

        try:
            if resize_image(input_path, output_path):
                print(f"✅ {img_file} → {output_path}")
                # Удаляем оригинал, если это не JPG (или если нужно)
                if img_file.lower() != "jpg":
                    os.remove(input_path)
            else:
                print(f"ℹ️ {img_file} уже маленькое — не сжимал.")
        except Exception as e:
            print(f"❌ Ошибка при обработке {img_file}: {str(e)}")

    print(f"\n🎉 Готово! Все фото оптимизированы для Telegram.")


if __name__ == "__main__":
    main()