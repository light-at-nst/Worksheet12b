#!/usr/bin/env python3

import sys
from pathlib import Path


def parse_args():
    if len(sys.argv) < 2:
        print("Usage: python3 summary.py <log_file> [field_position] [keyword]")
        sys.exit(1)

    filepath = Path(sys.argv[1])

    try:
        position = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    except ValueError:
        print("Error: Field position must be an integer.")
        sys.exit(1)

    if position < 0:
        print("Error: Field position cannot be negative.")
        sys.exit(1)

    if position > 7:
        print("Error: Field position must be between 0 and 7.")
        sys.exit(1)

    keyword = sys.argv[3].lower() if len(sys.argv) > 3 else ""

    return filepath, position, keyword


def read_logs(filepath):
    try:
        with filepath.open("r", encoding="utf-8") as file:
            return file.readlines()
    except OSError as error:
        print(f"Error reading file: {error}")
        sys.exit(1)


def count_fields(lines, position, keyword):
    counts = {}
    skipped = 0
    processed = 0

    for line in lines:
        if keyword and keyword not in line.lower():
            continue

        fields = line.split(maxsplit=7)

        if len(fields) < 8:
            skipped += 1
            continue

        if len(fields) <= position:
            skipped += 1
            continue

        field = fields[position]
        
        if position == 7:
            field = field.split()[0] if field.split() else ""
        
        if not field:
            skipped += 1
            continue
        
        counts[field] = counts.get(field, 0) + 1
        processed += 1

    return counts, processed, skipped

def get_top_five(counts):
    remaining = counts.copy()
    top = []

    for _ in range(min(5, len(remaining))):
        highest = None
        highest_count = -1

        for item, count in remaining.items():
            if count > highest_count:
                highest = item
                highest_count = count

        top.append((highest, highest_count))
        del remaining[highest]

    return top


def print_summary(counts, processed, skipped, keyword):
    print("\n========== LOG SUMMARY ==========\n")

    print(f"Matching records : {processed}")
    print(f"Skipped records  : {skipped}")

    if keyword:
        print(f"Keyword filter   : {keyword}")

    if not processed:
        print("\nNo valid records to summarize.")
        return

    print("\nTop 5:\n")

    top = get_top_five(counts)

    for item, count in top:
        percentage = count / processed * 100
        print(f"{item:<25} {count:>6} ({percentage:>6.2f}%)")

    print("\n========== FREQUENCY CHART ==========\n")

    max_count = top[0][1]

    for item, count in top:
        bar_length = round(count / max_count * 40)
        bar = "█" * bar_length
        print(f"{item:<20} {bar} {count}")


def main():
    filepath, position, keyword = parse_args()

    lines = read_logs(filepath)

    counts, processed, skipped = count_fields(
        lines,
        position,
        keyword
    )

    print(f"Total lines       : {len(lines)}")

    print_summary(
        counts,
        processed,
        skipped,
        keyword
    )


if __name__ == "__main__":
    main()
