"""Load and clean dog and cat breed data."""

from models import PetBreed
import math
import csv


def parse_temperament(text):
    """Return distinct lowercase traits, excluding blank entries."""
    return {
        trait.strip().lower()
        for trait in text.split(",")
        if trait.strip()
    }

def parse_weight(text):
    """Return a positive, finite weight in kg, or None if blank.

    Raise ValueError for invalid nonblank values.
    """
    text = text.strip()

    if not text:
        return None

    weight = float(text)

    if not math.isfinite(weight) or weight <= 0:
        raise ValueError("Weight must be a positive, finite number.")

    return weight

def load_breeds(file_path, species):
    """Load one breed CSV into a list of PetBreed objects.

    Species must be 'dog' or 'cat'. Names must be nonblank.
    IDs use species and CSV row number; duplicate names are preserved.
    Blank weights become None; invalid weights raise ValueError.
    """
    if species not in {"dog", "cat"}:
        raise ValueError("Species must be 'dog' or 'cat'.")

    breeds = []
    seen_ids = set()

    with open(file_path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        required_columns = {"BreedName", "MaleWtKg", "Temperment"}

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError("CSV is missing required columns.")

        for row_number, row in enumerate(reader, start=2):
            name = (row["BreedName"] or "").strip()

            if not name:
                raise ValueError(f"Missing breed name at row {row_number}.")

            breed_id = f"{species}:row:{row_number}"

            if breed_id in seen_ids:
                raise ValueError(f"Duplicate breed ID: {breed_id}")

            breed = PetBreed(
                breed_id=breed_id,
                name=name,
                species=species,
                male_weight_kg=parse_weight(row["MaleWtKg"] or ""),
                temperament=parse_temperament(row["Temperment"] or ""),
            )

            breeds.append(breed)
            seen_ids.add(breed_id)

    return breeds