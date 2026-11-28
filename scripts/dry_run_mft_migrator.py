# -*- coding: utf-8 -*-
"""
Универсальный инструмент для безопасной миграции каталогов на одном томе NTFS.
Реализует обязательный Dry-Run (холостой прогон) с проверкой коллизий перед выполнением.
"""

import os
import shutil
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

def dry_run_move(source_dir: str, target_dir: str):
    """
    Проверяет возможность безопасного переноса содержимого source_dir в target_dir.
    Возвращает (is_safe: bool, moved_items: list, collisions: list)
    """
    if not os.path.exists(source_dir):
        raise FileNotFoundError(f"Исходный каталог не найден: {source_dir}")

    src_items = os.listdir(source_dir)
    target_items = set(os.listdir(target_dir)) if os.path.exists(target_dir) else set()

    collisions = [it for it in src_items if it in target_items]
    is_safe = len(collisions) == 0

    print("=== РЕЗУЛЬТАТЫ DRY-RUN ПРОВЕРКИ ===")
    print(f"Источник:   {source_dir} ({len(src_items)} объектов)")
    print(f"Назначение: {target_dir} ({len(target_items)} объектов)")
    print(f"Коллизии:   {len(collisions)} шт.")
    if collisions:
        print(f"Обнаружены конфликты имён: {collisions[:5]}...")

    return is_safe, src_items, collisions

def execute_mft_move(source_dir: str, target_dir: str):
    """
    Выполняет быстрое перемещение через MFT указатели.
    """
    is_safe, items, collisions = dry_run_move(source_dir, target_dir)
    if not is_safe:
        raise RuntimeError(f"Операция прервана: обнаружены {len(collisions)} коллизий!")

    os.makedirs(target_dir, exist_ok=True)
    t0 = time.time()
    moved_count = 0

    for item in items:
        s = os.path.join(source_dir, item)
        d = os.path.join(target_dir, item)
        shutil.move(s, d)
        moved_count += 1

    try:
        os.rmdir(source_dir)
        print(f"Пустой исходный каталог удалён: {source_dir}")
    except OSError:
        pass

    elapsed = time.time() - t0
    print(f"Перемещено {moved_count} объектов за {elapsed:.3f} сек. (MFT Update)")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: python dry_run_mft_migrator.py <source_path> <target_path>")
    else:
        execute_mft_move(sys.argv[1], sys.argv[2])
