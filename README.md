# Waste Collection & Recycling Management CLI

A standard-library Python CLI application for managing waste collection records, recycling transactions, environmental analytics, and CSV/JSON reports.

## Repository Structure

```text
waste-management-cli/
├── .gitignore
├── README.md
├── data/
│   ├── collections.csv
│   └── recycling.json
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── collection.py
│   ├── recycling.py
│   ├── analytics.py
│   ├── reports.py
│   └── storage.py
└── tests/
    └── test_app.py
```

## Features

- **A. Waste Collection Management**: Add, display, search (by ID or area), update records, view pending collection areas, and view waste-type-wise summaries.
- **B. Recycling Management**: Record recyclable materials classified as `Plastic`, `Paper`, `Metal`, `Glass`, or `Organic`, calculate recyclable totals, update records, identify max waste-generating areas, and calculate recycling percentage.
- **C. Environmental Analytics**: Top 3 waste-generating areas, total waste collected, most common waste category, average waste per area, recyclable vs non-recyclable comparison, and low recycling rate areas.
- **D. Reports & Data Management**: Save/load collection records in CSV (`data/collections.csv`), store/load recycling transactions in JSON (`data/recycling.json`), and generate area-wise and environmental performance reports.

## Usage

Requires Python 3.8+ (no external packages needed).

Run the CLI:

```bash
python src/main.py
```

Run tests:

```bash
python -m unittest discover -s tests -v
```
