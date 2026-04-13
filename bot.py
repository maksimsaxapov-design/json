import asyncio
import json
import os
from aiogram import Bot, Dispatcher, types
from aiogram.types import FSInputFile
from aiogram.filters import Command

TOKEN = os.getenv("8759757544:AAEFeM9eLH-X5fRNFzORAwyqnfuiLvTlo-I")

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- OBJ парсер ---
def parse_obj(file_path):
    vertices, textures, normals, faces = [], [], [], []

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
                    face.append({
                        "v": int(vals[0]) if vals[0] else None,
                        "vt": int(vals[1]) if len(vals) > 1 and vals[1] else None,
                        "vn": int(vals[2]) if len(vals) > 2 and vals[2] else None
                    })
                faces.append(face)

    return {
        "type": "obj",
        "vertices": vertices,
        "textures": textures,
        "normals": normals,
        "faces": faces
    }

# --- GLTF парсер ---
def parse_gltf(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return {
        "type": "gltf",
        "data": data
    }

# --- старт ---
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Кидай .obj или .gltf файл 🚀")

# --- обработка файлов ---
@dp.message(lambda message: message.document)
async def handle_file(message: types.Message):
    doc = message.document
    file_name = doc.file_name.lower()

    file_path = f"temp_{doc.file_name}"
    json_path = f"{doc.file_name}.json"

    await bot.download(doc, destination=file_path)

    try:
        if file_name.endswith(".obj"):
            data = parse_obj(file_path)

        elif file_name.endswith(".gltf"):
            data = parse_gltf(file_path)

        else:
            await message.answer("Поддерживаются только .obj и .gltf")
            return

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        await message.answer_document(FSInputFile(json_path))

    except Exception as e:
        await message.answer(f"Ошибка: {e}")

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
        if os.path.exists(json_path):
            os.remove(json_path)

# --- запуск ---
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
