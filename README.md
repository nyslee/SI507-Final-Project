# Pet Breed Finder

An SI 507 project for exploring dog and cat breed records through
search, preference matching, and side-by-side comparison.

## Features

- Filter by species and optional maximum recorded male weight.
- Rank records by the number of matching temperament preferences.
- Search breed names and view individual records.
- Compare two records and their shared temperament traits.
- Display notices about conflicting same-name source records.

## Setup

Open a terminal in the project folder.

Create and activate a virtual environment on macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Data

Source: [Pet Breed Characteristics on Kaggle](https://www.kaggle.com/datasets/rturley/pet-breed-characteristics).

Place these original files inside the data folder:

- dog_breed_characteristics.csv
- cat_breed_characteristics.csv

The inspected files contain 250 dog records and 67 cat records.
No API key or live scraping is required to run the application.

## Run the App

```bash
python -m streamlit run app.py
```

Open the Local URL printed in the terminal.
Keep the terminal running while using the app.
Press Ctrl+C to stop the server.

## Run Tests

```bash
python -m pytest -q
```

Tests check data cleaning, record identity, filtering, trait indexing,
ranking, fallback behavior, search, and record retrieval.

## Run the Benchmark

```bash
python benchmark.py
```

The benchmark checks agreement between linear and indexed matching
and measures query times separately from finder construction.
Results depend on the machine and query.

## Project Files

- models.py: PetBreed class and breed-level behavior.
- data_loader.py: CSV loading and cleaning.
- finder.py: indexing, filtering, matching, search, and retrieval.
- app.py: Streamlit interface.
- benchmark.py: algorithm comparison.
- tests/: pytest test suite.
- SPEC.md: contracts, algorithm rationale, and limitations.
- AI_LOG.md: record of AI assistance and project decisions.

## Limitations

Results describe recorded breed characteristics, not guarantees
about individual animals. Weight refers to recorded male weight.

Temperament matching uses exact normalized traits, not synonyms.
Scores count matched preferences; they are not probabilities.

The source contains conflicting Giant Schnauzer records.
Both are retained with distinct IDs and have not been reconciled.

Record IDs depend on species and CSV row number, so changing the
source row order changes those IDs.

The dataset is small. Benchmark results do not establish performance
on larger datasets.