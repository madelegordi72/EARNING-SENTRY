# quick_sort.py
# Copied from M06 SurpriseQuickSort: partition_by_surprise, insertion_sort, and _sort
# Changed: the functions are plain functions now, not class methods
# Executed by: Madeleine
# Section: AIT 512-001


def partition_by_surprise(a, start, end):
    # Same idea as PartitionArray.partition3 from Task 3

    # Find the median of the first, middle, and last surprise values
    middle = start + (end - start) // 2
    first_value = a[start].surprise_pct
    middle_value = a[middle].surprise_pct
    last_value = a[end].surprise_pct

    if first_value <= middle_value <= last_value or last_value <= middle_value <= first_value:
        median_spot = middle
    elif middle_value <= first_value <= last_value or last_value <= first_value <= middle_value:
        median_spot = start
    else:
        median_spot = end

    # Move the median record to the first spot so it becomes the pivot
    a[start], a[median_spot] = a[median_spot], a[start]
    pivot = a[start].surprise_pct

    # i walks right and j walks left
    i = start
    j = end + 1

    while True:
        # Move i right until we find a surprise that is not smaller than the pivot
        i += 1
        while a[i].surprise_pct < pivot:
            if i == end:
                break
            i += 1

        # Move j left until we find a surprise that is not bigger than the pivot
        j -= 1
        while pivot < a[j].surprise_pct:
            if j == start:
                break
            j -= 1

        # When the walkers meet or cross every record is on the correct side
        if i >= j:
            break

        # Both records are on the wrong side so swap them
        a[i], a[j] = a[j], a[i]

    # Put the pivot record into its final spot
    a[start], a[j] = a[j], a[start]
    return j

def insertion_sort(a, start, end):
    # Insertion sort only on the piece from start to end
    for i in range(start + 1, end + 1):
        record = a[i]
        j = i - 1
        while j >= start and a[j].surprise_pct > record.surprise_pct:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = record

def _sort(a, start, end, insertion_sort_length):
    # A piece with one record or no records is already sorted
    if end <= start:
        return

    # Small pieces are faster with insertion sort
    if end - start + 1 <= insertion_sort_length:
        insertion_sort(a, start, end)
        return

    # Partition and then sort the left part and the right part
    pivot_spot = partition_by_surprise(a, start, end)
    _sort(a, start, pivot_spot - 1, insertion_sort_length)
    _sort(a, pivot_spot + 1, end, insertion_sort_length)

def quick_sort(records):
    # Sort the whole list from smallest surprise to biggest surprise
    _sort(records, 0, len(records) - 1, 10)
