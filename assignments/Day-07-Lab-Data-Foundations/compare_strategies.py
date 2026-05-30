import os
from pathlib import Path
from src.chunking import ChunkingStrategyComparator

def main():
    comparator = ChunkingStrategyComparator()
    
    # Select 3 files from many historical documents and some baseline files
    files_to_compare = [
        "data/TRẦN NHAN TONG.md",
        "data/NIÊN BIỂU KHÁI QUÁT CÁC SỰ KIỆN CÓ LIÊN QUAN TỚI VĂN HỌC.md",
        "data/python_intro.txt"
    ]
    
    for file_path in files_to_compare:
        if not os.path.exists(file_path):
            print(f"Skipping {file_path} - not found.")
            continue
            
        text = Path(file_path).read_text(encoding="utf-8")
        print(f"\n=== Comparison for: {file_path} ===")
        results = comparator.compare(text)
        
        # Headers for the table format
        print("| Strategy | Chunk Count | Avg Length |")
        print("|----------|-------------|------------|")
        for strategy, metrics in results.items():
            print(f"| {strategy} | {metrics['count']} | {metrics['avg_length']:.2f} |")

if __name__ == "__main__":
    main()
