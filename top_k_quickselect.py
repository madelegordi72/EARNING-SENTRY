# top_k_quickselect.py
# Program: Top K by quickselect
# Executed by: Madeleine
# Section: AIT 512-001

# partition_by_surprise and _sort are copied from quick_sort.py (from M06)
from quick_sort import partition_by_surprise, _sort


def top_k_quickselect(records, k):
    # Make a copy so the original list keeps its order
    a = list(records)
    n = len(a)

    # Never ask for more records than we have, and handle k of zero
    k = min(k, n)
    if k <= 0:
        return []

    # In a smallest-to-biggest list, the top k start at this position
    target = n - k

    # Split the list around pivots until the target spot is fixed
    # The target always stays inside the range from low to high
    low = 0
    high = n - 1
    while low < high:
        pivot_spot = partition_by_surprise(a, low, high)
        if pivot_spot == target:
            break
        elif pivot_spot < target:
            # The target is on the right side, so drop the left side
            low = pivot_spot + 1
        else:
            # The target is on the left side, so drop the right side
            high = pivot_spot - 1

    # Every record from the target spot to the end is in the top k
    # They are not in order yet, so sort only those k records
    _sort(a, target, n - 1, 10)

    # Biggest surprise first
    top_records = a[target:]
    top_records.reverse()
    return top_records
