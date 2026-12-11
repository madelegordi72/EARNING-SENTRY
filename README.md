# EarningsWatch Season Desk

A terminal tool that finds the largest earnings surprises across a client list. A junior analyst uses it to pull Q1 to Q4 surprise numbers, see the top surprises represented as variable K, and save a report for a supervisor.

Built for AIT 512 (Data Structures), George Mason University, Fall 2026. Executed by Madeleine Gordillo.

## The Problem

A supervisor needs each client's quarterly earnings surprises before Monday. Sorting every result by hand is slow, and a full sort does more work than the question needs. The tool answers the question directly: which results matter most, and which client was the most surprising in each direction.

## What It Does

| Option | What the analyst gets |
|---|---|
| 1 | Loads the nine-client list (Y/N confirm) |
| 2 to 5 | Q1 to Q4 table for the season (Jan-Mar, Apr-Jun, Jul-Sep, Oct-Dec) |
| 6 | Top K biggest surprises (K = 10 by default, change with Y/N) |
| 7 | Lowest and highest surprise for each client |
| 8 | Saves a text report to `reports/` (Y/N confirm) |
| 9 | Quit |

The season is 2025, the most recent calendar year with results in all four quarters.

## How the Analyst Uses It

1. **Opening screen.** The scenario and the menu.
   ![Opening screen](screenshots/01_opening_screen.png)
2. **Load the client list.** The tool confirms before loading.
   ![Load client list](screenshots/02_load_clients.png)
3. **Q1 table.** Each client's estimate, actual, and surprise percent.
   ![Q1 table](screenshots/03_q1_table.png)
4. **Top K.** The biggest surprises, ranked, with K changed on request.
   ![Top K](screenshots/04_top_k.png)
5. **Lowest and highest per client.** The most and least surprising result for each client.
   ![Lowest and highest](screenshots/06_lowest_highest.png)
6. **Save the report.** The tool confirms, then writes the file.
   ![Save report](screenshots/05_save_report.png)
   ![Saved report file](screenshots/07_saved_report_file.png)

Note: BA's lowest value (-213.9%) comes from an EPS estimate near zero. The percent is correct by the formula but exaggerated by the small denominator.

## How It Works

Surprise percent for each result:

    surprise % = (EPS actual - EPS estimate) / |EPS estimate| x 100

Two Top-K methods are implemented and tested:

- **Full sort then take K.** Quick sort (median-of-three pivot, insertion sort for pieces of 10 or fewer records), then the last K records, reversed.
- **Quickselect then sort the top K.** Partitions until the pivot lands at index N - K, then sorts only the top K slice. How many results our tool is sorting is represented by variable (N).

Both return the same answer. The unit tests cover ties, K larger than the list, sorted and reversed input, equal values, K = 0, and an empty list.

## Results

Measured with `time.perf_counter` over 31 trials per setting, each checked against a sorted answer. Measured on a laptop, not on AWS hardware.

| Setting | Full sort (mean) | Quickselect (mean) |
|---|---|---|
| N = 2,000, K = 10 | 1.979 ms | 0.290 ms |
| N = 12,000, K = 10 | 17.319 ms | 2.792 ms |
| N = 10,000, K = 10 | 12.461 ms | 4.332 ms |
| N = 10,000, K = 5,000 | 14.193 ms | 8.294 ms |

Peak extra memory (tracemalloc) is nearly the same for both methods, about 94 KB at N = 12,000.

## Tech Stack

- Python 3 standard library only (`csv`, `datetime`, `os`)
- Terminal interface, no GUI framework
- Data: 411 defense-sector earnings results for nine tickers (BA, GD, HII, LDOS, LHX, LMT, NOC, RTX, TXT), 2015 to 2026

## How to Run

From the `season_desk` folder:

    python season_desk.py

Reports are saved to `reports/`.

## Data Source

Earnings results come from a public GitHub dataset: https://github.com/dylan-jeon/earnings-surprise-analysis. The stored surprise column disagrees with the formula in 13 rows, so surprise is recalculated from the EPS fields.

## How AI Was Used

Claude (Anthropic) helped plan the project, draft the write-up, and write the terminal program from my design. I wrote the test cases, ran the tests, checked the output, and wrote the code notes in my own words. The full disclosure is in the course journal.
