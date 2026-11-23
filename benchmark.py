"""Compare matching query times on the real breed dataset."""

from pathlib import Path
from statistics import median
from timeit import repeat

from data_loader import load_breeds
from finder import BreedFinder


def summarize(results):
    """Return IDs and scores in their returned order."""
    return [(breed.breed_id, score) for breed, score in results]


def main():
    project_dir = Path(__file__).resolve().parent

    dogs = load_breeds(
        project_dir / "data/dog_breed_characteristics.csv", "dog"
    )
    cats = load_breeds(
        project_dir / "data/cat_breed_characteristics.csv", "cat"
    )
    breeds = dogs + cats
    finder = BreedFinder(breeds)

    queries = [
        ("Two traits, small dogs", ["playful", "intelligent"], "dog", 10),
        ("One trait, either species", ["gentle"], None, None),
        ("No preferences", [], None, None),
        ("Unmatched trait fallback", ["not-a-recorded-trait"], None, None),
    ]

    runs = 500
    repeats = 5

    print(f"Records: {len(breeds)}")
    print(f"Python timing: median of {repeats} batches, {runs} calls each")
    print("Data loading is excluded from all timings.\n")

    build_times = repeat(
        lambda: BreedFinder(breeds),
        number=runs,
        repeat=repeats,
    )
    print(
        "Finder construction (dictionary + index): "
        f"{median(build_times) / runs * 1_000:.4f} ms/build\n"
    )

    for label, traits, species, weight in queries:
        linear = finder.match_linear(traits, species, weight)
        indexed = finder.match_indexed(traits, species, weight)

        assert summarize(linear) == summarize(indexed), label

        print(f"{label} — {len(linear)} results")

        for method_name in ["match_linear", "match_indexed"]:
            method = getattr(finder, method_name)

            times = repeat(
                lambda: method(traits, species, weight),
                number=runs,
                repeat=repeats,
            )
            milliseconds = median(times) / runs * 1_000

            print(f"  {method_name}: {milliseconds:.4f} ms/query")

        print()


if __name__ == "__main__":
    main()