import os
import re

# Папка с фото
STARS_DIR = "star"

# Словарь для замены частей имён на красивые названия (ключ — в нижнем регистре!)
NAME_REPLACEMENTS = {
    # Телескопы
    "webb": "телескоп Джеймс Уэбб",
    "hubble": "телескоп Хаббл",
    "chandra": "обсерватория Чандра",
    "nasa": "NASA",
    "esa": "ESA",
    "eso": "ESO",

    # Объекты
    "galaxy": "галактика",
    "nebula": "туманность",
    "cluster": "звёздное скопление",
    "supernova": "сверхновая",
    "blackhole": "чёрная дыра",
    "orion": "Ориона",
    "carina": "Киль",
    "eagle": "Орла",
    "crab": "Крабовидная",
    "andromeda": "Андромеды",
    "milkyway": "Млечный Путь",
    "westerlund": "Вестерлунд",

    # Прочее
    "fresh": "новый взгляд",
    "look": "взгляд",
    "view": "вид",
    "composite": "композитное изображение",
    "infrared": "инфракрасное изображение",
    "xray": "рентгеновское изображение",
}

# Описания по ключевым словам
DESCRIPTION_TEMPLATES = {
    "westerlund": "Один из самых массивных молодых звёздных скоплений в нашей галактике, расположенный на расстоянии около 13 000 световых лет.",
    "orion": "Один из ближайших к Земле регионов звёздообразования, видимый невооружённым глазом в созвездии Ориона.",
    "carina": "Огромный регион звёздообразования в созвездии Киль, содержащий одни из самых ярких и массивных звёзд.",
    "eagle": "Знаменитая туманность Орла, известная своими «Столпами творения» — облаками газа и пыли, где рождаются звёзды.",
    "crab": "Остаток сверхновой звезды, взорвавшейся в 1054 году, наблюдаемый китайскими астрономами.",
    "andromeda": "Ближайшая к Млечному Пути спиральная галактика, находящаяся на расстоянии 2,5 миллиона световых лет.",
    "blackhole": "Область пространства с настолько сильной гравитацией, что ничто, даже свет, не может покинуть её пределы.",
    "webb": "Изображение получено с помощью космического телескопа Джеймс Уэбб — самого мощного инфракрасного телескопа в истории.",
    "hubble": "Снимок сделан легендарным космическим телескопом Хаббл, работающим с 1990 года.",
    "chandra": "Данные получены рентгеновской обсерваторией Чандра, позволяющей изучать горячие газы и экстремальные объекты.",
    "galaxy": "Спиральная галактика — гигантское скопление звёзд, газа и пыли, связанное гравитацией.",
    "nebula": "Межзвёздное облако газа и пыли, где рождаются новые звёзды или остаются следы их гибели.",
}


def clean_name(filename):
    """Преобразует имя файла в читаемое название, сохраняя заглавные обозначения (M51, NGC и т.д.)"""
    name = os.path.splitext(filename)[0]
    # Заменяем недопустимые символы на дефис, НЕ переводя в нижний регистр
    name = re.sub(r'[^a-zA-Z0-9-]', '-', name)
    parts = [p for p in name.split('-') if p]

    title_parts = []
    for part in parts:
        lower_part = part.lower()
        if lower_part in NAME_REPLACEMENTS:
            title_parts.append(NAME_REPLACEMENTS[lower_part])
        else:
            # Сохраняем заглавные обозначения: M51, NGC1234, IC443 и т.д.
            if re.match(r'^[A-Z]+[0-9]+$', part):
                title_parts.append(part)
            elif part.isdigit():
                title_parts.append(part)
            else:
                title_parts.append(part.capitalize())

    return " ".join(title_parts) or "Космический объект"


def generate_description(filename):
    """Генерирует описание на основе имени файла"""
    name = os.path.splitext(filename)[0].lower()

    description_parts = []
    for keyword, desc in DESCRIPTION_TEMPLATES.items():
        if keyword in name:
            description_parts.append(desc)

    if not description_parts:
        description_parts = [
            "Этот снимок показывает удивительную красоту Вселенной.",
            "Изображение получено с помощью современных космических телескопов."
        ]

    description_parts.append(
        "\nЭто изображение помогает астрономам изучать процессы звёздообразования, эволюции галактик и природу экстремальных космических объектов."
    )

    return " ".join(description_parts)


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
        print("😿 В папке нет изображений.")
        return

    print(f"Найдено {len(image_files)} изображений. Генерирую описания...\n")

    for img_file in image_files:
        base_name = os.path.splitext(img_file)[0]
        txt_path = os.path.join(STARS_DIR, base_name + ".txt")

        title = clean_name(img_file)
        description = generate_description(img_file)

        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(f"{title}\n\n{description}")

        print(f"✅ {img_file} → {txt_path}")

    print(f"\n🎉 Готово! Создано {len(image_files)} описаний.")


if __name__ == "__main__":
    main()