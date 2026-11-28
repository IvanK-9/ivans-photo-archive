# -*- coding: utf-8 -*-
"""
Оффлайн-анализатор CSV-индекса архива (Zero-Disk-Load).
Позволяет получать срезы по форматам, объёмам и структуре без чтения диска с фото.
"""

import csv
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding='utf-8')

def analyze_index(csv_path: str, filter_prefix: str = ""):
    total_files = 0
    total_bytes = 0
    extensions = Counter()
    top_folders = defaultdict(lambda: {'count': 0, 'size': 0})

    filter_prefix_lower = filter_prefix.lower()

    with open(csv_path, 'r', encoding='utf-8', errors='replace') as f:
        reader = csv.DictReader(f)
        for row in reader:
            p = row['path']
            if filter_prefix_lower and not p.lower().startswith(filter_prefix_lower):
                continue

            sz = int(row.get('size_bytes', 0))
            total_files += 1
            total_bytes += sz

            ext = p.split('.')[-1].lower() if '.' in p else 'no_ext'
            extensions[ext] += 1

            rel = p[len(filter_prefix):].lstrip('\\/') if filter_prefix else p
            top = rel.split('\\')[0] if '\\' in rel else rel.split('/')[0]
            top_folders[top]['count'] += 1
            top_folders[top]['size'] += sz

    print("=== ОТЧЁТ АНАЛИЗА ИНДЕКСА ===")
    print(f"Всего файлов:  {total_files:,}")
    print(f"Общий объём:   {total_bytes / (1024**3):.2f} ГБ")
    print("\nТоп-5 расширений:")
    for ext, count in extensions.most_common(5):
        print(f"  .{ext:10s}: {count:,} шт.")

    print("\nТоп каталогов:")
    for folder, data in sorted(top_folders.items(), key=lambda x: x[1]['size'], reverse=True)[:10]:
        print(f"  {folder:30s}: {data['count']:6d} файлов ({data['size'] / (1024**3):.2f} ГБ)")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python inventory_analyzer.py <path_to_inventory.csv> [filter_prefix]")
    else:
        prefix = sys.argv[2] if len(sys.argv) > 2 else ""
        analyze_index(sys.argv[1], prefix)
