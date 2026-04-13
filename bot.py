import asyncio
import json
import os
from aiogram import Bot, Dispatcher, types
from aiogram.types import FSInputFile
from aiogram.filters import Command

TOKEN = "8759757544:AAEFeM9eLH-X5fRNFzORAwyqnfuiLvTlo-I"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- Парсер OBJ ---
def parse_obj(file_path):
    vertices = []
    textures = []
    normals = []
    faces = []

    with open(file_path, "r") as f:
        for line in f:
            if line.startswith("v "):
                vertices.append(list(map(float, line.split()[1:])))
            elif line.startswith("vt "):
                textures.append(list(map(float, line.split()[1:])))
            elif line.startswith("vn "):
                normals.append(list(map(float, line.split()[1:])))
            elif line.startswith("f "):
                face = []
                for part in line.split()[1:]:
                    vals = part.split("/")
                    v_idx = int(vals[0]) if vals[0] else None
                    vt_idx = int(vals[1]) if len(vals) > 1 and vals[1] else None
                    vn_idx = int(vals[2]) if len(vals) > 2 and vals[2] else None
                    face.append({
                        "v": v_idx,
                        "vt": vt_idx,
                        "vn": vn_idx
                    })
                faces.append(face)

    return {
        "vertices": vertices,
        "textures": textures,
        "normals": normals,
        "faces": faces
    }

# --- Команда старт ---
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Отправь .obj файл, и я конвертирую его в JSON 🚀")

# --- Обработка файла ---
@dp.message(lambda message: message.document is not None)
async def handle_file(message: types.Message):
    doc = message.document

    if not doc.file_name.endswith(".obj"):
        await message.answer("Пожалуйста, отправь файл с расширением .obj")
        return

    file_path = f"temp_{doc.file_name}"
    json_path = f"{doc.file_name}.json"

    # скачать файл
    await bot.download(doc, destination=file_path)

    try:
        data = parse_obj(file_path)

        # сохранить JSON
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        # отправить обратно
        await message.answer_document(FSInputFile(json_path))

    except Exception as e:
        await message.answer(f"Ошибка: {e}")

    finally:
        # очистка
        if os.path.exists(file_path):
            os.remove(file_path)
        if os.path.exists(json_path):
            os.remove(json_path)

# --- Запуск ---
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
