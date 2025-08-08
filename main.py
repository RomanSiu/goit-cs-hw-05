import argparse
import asyncio
import logging
from pathlib import Path
import shutil
import aiofiles.os
import time

# Налаштування логування
logging.basicConfig(
    filename="file_sorter.log",
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(message)s"
)


async def copy_file(file_path: Path, output_dir: Path):
    """
    Асинхронно копіює файл у папку призначення на основі розширення.
    """
    try:
        ext = file_path.suffix.lower().lstrip(".") or "no_extension"
        target_folder = output_dir / ext
        await aiofiles.os.makedirs(target_folder, exist_ok=True)

        target_path = target_folder / file_path.name
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, shutil.copy2, file_path, target_path)

    except Exception as e:
        logging.error(f"Помилка копіювання {file_path}: {e}")


async def read_folder(source_dir: Path, output_dir: Path):
    """
    Асинхронно читає всі файли у вихідній папці та копіює їх за розширенням.
    """
    tasks = []
    try:
        for file_path in source_dir.rglob("*"):
            if file_path.is_file():
                tasks.append(copy_file(file_path, output_dir))
        await asyncio.gather(*tasks)

    except Exception as e:
        logging.error(f"Помилка читання папки {source_dir}: {e}")


def parse_args():
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширенням")
    parser.add_argument("source", type=str, help="Шлях до вихідної папки")
    parser.add_argument("output", type=str, help="Шлях до цільової папки")
    return parser.parse_args()


async def main():
    args = parse_args()
    source_dir = Path(args.source)
    output_dir = Path(args.output)

    if not source_dir.exists() or not source_dir.is_dir():
        logging.error(f"Вихідна папка не існує або не є директорією: {source_dir}")
        return

    await read_folder(source_dir, output_dir)


if __name__ == "__main__":
    start = time.time()
    asyncio.run(main())
    print(time.time() - start)
