# create_txt.py
import os

folder = "Звезды"
if not os.path.exists(folder):
    print("❌ Папка 'Звезды' не найдена!")
    exit()

for file in os.listdir(folder):
    if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
        name = os.path.splitext(file)[0]
        txt_file = os.path.join(folder, name + ".txt")
        if not os.path.exists(txt_file):
            with open(txt_file, 'w', encoding='utf-8') as f:
                f.write(f"{name}\n\nОписание отсутствует.")
            print(f"Создано: {txt_file}")

print("✅ Все .txt файлы готовы!")