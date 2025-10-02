# compress_images.py — исправленная и рабочая версия
from PIL import Image
import os

STARS_DIR = "star"
MAX_WIDTH = 800
MAX_HEIGHT = 600
MAX_FILE_SIZE_KB = 500  # Максимальный размер файла после сжатия (в КБ)


def should_compress(file_path):
    """Проверяет, нужно ли сжимать файл по размеру."""
    if not os.path.exists(file_path):
        return False
    size_kb = os.path.getsize(file_path) / 1024
    return size_kb > MAX_FILE_SIZE_KB


def process_image(input_path):
    """
    Обрабатывает одно изображение:
    - Если PNG с прозрачностью → сжимает как PNG
    - Иначе → конвертирует в JPEG и сжимает
    Возвращает путь к новому файлу или None в случае ошибки.
    """
    try:
        with Image.open(input_path) as img:
            original_size_kb = os.path.getsize(input_path) / 1024
            filename = os.path.basename(input_path)
            name, ext = os.path.splitext(filename)
            output_dir = os.path.dirname(input_path)

            # Пропорциональное изменение размера, если нужно
            width, height = img.size
            needs_resize = width > MAX_WIDTH or height > MAX_HEIGHT

            if needs_resize:
                ratio = min(MAX_WIDTH / width, MAX_HEIGHT / height)
                new_size = (int(width * ratio), int(height * ratio))
                img = img.resize(new_size, Image.LANCZOS)

            # Определяем формат сохранения
            if input_path.lower().endswith('.png') and img.mode in ('RGBA', 'LA'):
                # PNG с прозрачностью → сохраняем как PNG
                output_path = os.path.join(output_dir, f"{name}.png")
                img.save(output_path, 'PNG', optimize=True)
            else:
                # Всё остальное → конвертируем в RGB и сохраняем как JPEG
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                output_path = os.path.join(output_dir, f"{name}.jpg")
                img.save(output_path, 'JPEG', quality=85, optimize=True)

            new_size_kb = os.path.getsize(output_path) / 1024

            # Если файл всё ещё слишком большой — попробуем сильнее сжать (только для JPEG)
            if new_size_kb > MAX_FILE_SIZE_KB and output_path.lower().endswith('.jpg'):
                for q in [70, 60, 50]:
                    img.save(output_path, 'JPEG', quality=q, optimize=True)
                    new_size_kb = os.path.getsize(output_path) / 1024
                    if new_size_kb <= MAX_FILE_SIZE_KB:
                        break

            return output_path, original_size_kb, new_size_kb

    except Exception as e:
        print(f"❌ Ошибка при обработке {input_path}: {e}")
        return None, None, None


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

        # Проверяем, нужно ли сжимать по размеру
        if not should_compress(input_path):
            print(f"ℹ️ {img_file} уже маленькое — не сжимал.")
            continue

        result = process_image(input_path)
        output_path, orig_kb, new_kb = result

        if output_path:
            # Удаляем оригинал ТОЛЬКО если он отличается от результата
            if input_path != output_path:
                try:
                    os.remove(input_path)
                    print(f"✅ {img_file} → {os.path.basename(output_path)} ({orig_kb:.1f} КБ → {new_kb:.1f} КБ)")
                except Exception as e:
                    print(f"⚠️ Не удалось удалить оригинал {img_file}: {e}")
            else:
                print(f"✅ {img_file} перезаписан ({orig_kb:.1f} КБ → {new_kb:.1f} КБ)")
        else:
            print(f"❌ Пропущено из-за ошибки: {img_file}")

    print(f"\n🎉 Готово! Все фото оптимизированы для Telegram и Git.")


if __name__ == "__main__":
    main()