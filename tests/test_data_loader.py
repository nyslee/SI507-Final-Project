import pytest

from data_loader import parse_temperament, parse_weight
from data_loader import load_breeds


def test_temperament_cleaning():
    assert parse_temperament("Gentle, Playful, Gentle") == {
        "gentle", "playful"
    }


def test_blank_temperament():
    assert parse_temperament(" , ") == set()


def test_blank_weight():
    assert parse_weight("   ") is None


def test_numeric_weight():
    assert parse_weight(" 4.5 ") == 4.5


@pytest.mark.parametrize(
    "text",
    ["unknown", "-4", "0", "nan", "inf"],
)
def test_invalid_weight(text):
    with pytest.raises(ValueError):
        parse_weight(text)

def test_loader_preserves_same_name_records(tmp_path):
    csv_file = tmp_path / "breeds.csv"
    csv_file.write_text(
        "BreedName,MaleWtKg,Temperment\n"
        "Example Breed,38,\"Loyal, Intelligent\"\n"
        "Example Breed,31,\"Playful, Intelligent\"\n",
        encoding="utf-8",
    )

    breeds = load_breeds(csv_file, "dog")

    assert len(breeds) == 2
    assert breeds[0].breed_id == "dog:row:2"
    assert breeds[1].breed_id == "dog:row:3"
    assert breeds[0].name == breeds[1].name == "Example Breed"
    assert breeds[0].male_weight_kg == 38.0
    assert breeds[1].male_weight_kg == 31.0
    assert breeds[0].temperament == {"loyal", "intelligent"}
    assert breeds[1].temperament == {"playful", "intelligent"}


@pytest.mark.parametrize(
    "contents",
    [
        # Required column is missing.
        "BreedName,MaleWtKg\nExample,8\n",

        # Breed name is blank.
        "BreedName,MaleWtKg,Temperment\n,8,Playful\n",

        # Nonblank weight is invalid.
        "BreedName,MaleWtKg,Temperment\nExample,unknown,Playful\n",
    ],
)
def test_loader_rejects_invalid_data(tmp_path, contents):
    csv_file = tmp_path / "invalid.csv"
    csv_file.write_text(contents, encoding="utf-8")

    with pytest.raises(ValueError):
        load_breeds(csv_file, "dog")