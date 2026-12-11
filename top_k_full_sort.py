# top_k_full_sort.py
# Program: Top K by full quick sort
# Executed by: Madeleine
# Section: AIT 512-001

# quick_sort is the sort method from M06 (SurpriseQuickSort.sort),
# copied into this project with partition_by_surprise and _sort.
# It sorts from smallest surprise to biggest surprise.
from quick_sort import quick_sort


class EarningsRecord:
    def __init__(self, ticker, earnings_date, eps_estimate, eps_actual):
        self.ticker = ticker
        self.earnings_date = earnings_date
        self.eps_estimate = eps_estimate
        self.eps_actual = eps_actual
        # Surprise percent, calculated the same way as in M06
        self.surprise_pct = (eps_actual - eps_estimate) / abs(eps_estimate) * 100


def top_k_full_sort(records, k):
    # Make a copy so the original list keeps its order
    copy_of_records = list(records)

    # Sort every record, smallest surprise first
    quick_sort(copy_of_records)

    # The biggest surprises are at the end of the list
    # Find where the last k records start, and never go below zero
    start = max(len(copy_of_records) - k, 0)
    top_records = copy_of_records[start:]

    # Reverse so the biggest surprise comes first
    top_records.reverse()
    return top_records