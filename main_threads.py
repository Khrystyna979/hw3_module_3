from pathlib import Path
from threading import Thread
from concurrent.futures import ThreadPoolExecutor
import logging
import argparse
from shutil import copyfile

parser = argparse.ArgumentParser(description="Сортування файлів за розширеннями з використанням багатопотоковості.")
parser.add_argument("source", help="Шлях до вихідної директорії.")
parser.add_argument(
    "output",
    nargs="?",
    default="dist",
    help="Шлях до цільової директорії (за замовчуванням: 'dist').",
)

args = parser.parse_args()

source_path = Path(args.source)
output_path = Path(args.output)

def sort_dir(source_path: Path, pool: ThreadPoolExecutor):

    dir_threads = []

    for el in source_path.iterdir():
        if el.is_dir():
            inner_process = Thread(target=sort_dir, args=(el, pool))
            inner_process.start()
            dir_threads.append(inner_process)
        else:
            pool.submit(copy_file, el)

    for t in dir_threads:
        t.join()
    
def copy_file(file: Path):
    try:
        suffix = file.suffix.lower()
        new_path = output_path / suffix[1:]
        new_path.mkdir(exist_ok=True, parents=True)
        final_path = new_path / file.name
        copyfile(file, final_path)
        logging.debug(f'Додано файл {file.name} до папки {new_path.name}')
    except OSError as e:
        logging.error(f'Не вдалося скопіювати {file}: {e}')

if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG, format='%(threadName)s %(message)s')

    if not source_path.is_dir():
        logging.error(f'Вихідна папка не знайдена: {source_path}')
    else:
        with ThreadPoolExecutor(max_workers=10) as pool:
            sort_dir(source_path, pool)

        logging.debug('Сортування завершено')


