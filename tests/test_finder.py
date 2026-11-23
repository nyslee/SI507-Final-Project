import pytest

from finder import BreedFinder
from models import PetBreed


def test_index_preserves_all_breeds_sharing_trait():
    dog = PetBreed("dog:a", "A", "dog", 8, {"playful", "gentle"})
    cat = PetBreed("cat:b", "B", "cat", 5, {"playful"})

    finder = BreedFinder([dog, cat])

    assert finder.trait_index == {
        "playful": {"dog:a", "cat:b"},
        "gentle": {"dog:a"},
    }
    assert finder.breeds["dog:a"] is dog
    assert finder.breeds["cat:b"] is cat


def test_index_normalizes_traits_and_skips_blanks():
    breed = PetBreed(
        "dog:a", "A", "dog", 8,
        {" Playful ", "PLAYFUL", " "},
    )

    finder = BreedFinder([breed])

    assert finder.trait_index == {"playful": {"dog:a"}}


def test_finder_rejects_duplicate_ids():
    first = PetBreed("dog:a", "A", "dog", 8, {"gentle"})
    second = PetBreed("dog:a", "B", "dog", 12, {"playful"})

    with pytest.raises(ValueError, match="Duplicate breed ID"):
        BreedFinder([first, second])


def test_eligible_breeds_applies_species_and_weight():
    small_dog = PetBreed("dog:a", "A", "dog", 10, set())
    large_dog = PetBreed("dog:b", "B", "dog", 20, set())
    unknown_dog = PetBreed("dog:c", "C", "dog", None, set())
    cat = PetBreed("cat:d", "D", "cat", 5, set())

    finder = BreedFinder([small_dog, large_dog, unknown_dog, cat])

    both_species = finder.eligible_breeds(max_weight_kg=10)
    assert {breed.breed_id for breed in both_species} == {
        "dog:a", "cat:d"
    }

    dogs_only = finder.eligible_breeds(
        species="dog", max_weight_kg=10
    )
    assert [breed.breed_id for breed in dogs_only] == ["dog:a"]

    dogs_without_limit = finder.eligible_breeds(species="dog")
    assert {breed.breed_id for breed in dogs_without_limit} == {
        "dog:a", "dog:b", "dog:c"
    }


@pytest.mark.parametrize("method_name", ["match_linear", "match_indexed"])
def test_matching_ranks_and_excludes_zero_scores(method_name):
    zero = PetBreed("dog:c", "Charlie", "dog", 8, {"quiet"})
    one = PetBreed("dog:a", "Alpha", "dog", 8, {"playful"})
    two = PetBreed(
        "dog:b", "Bravo", "dog", 8, {"playful", "intelligent"}
    )

    finder = BreedFinder([zero, one, two])

    results = getattr(finder, method_name)(["playful", "intelligent"])

    assert [
        (breed.breed_id, score) for breed, score in results
    ] == [
        ("dog:b", 2),
        ("dog:a", 1),
    ]


@pytest.mark.parametrize("method_name", ["match_linear", "match_indexed"])
def test_matching_returns_alphabetical_fallback(method_name):
    bravo = PetBreed("dog:b", "Bravo", "dog", 8, {"quiet"})
    alpha = PetBreed("dog:a", "Alpha", "dog", 8, {"gentle"})

    finder = BreedFinder([bravo, alpha])

    results = getattr(finder, method_name)(["playful"])

    assert [
        (breed.breed_id, score) for breed, score in results
    ] == [
        ("dog:a", 0),
        ("dog:b", 0),
    ]


@pytest.mark.parametrize("method_name", ["match_linear", "match_indexed"])
def test_ineligible_match_does_not_prevent_fallback(method_name):
    heavy_match = PetBreed(
        "dog:a", "Alpha", "dog", 20, {"playful"}
    )
    eligible_nonmatch = PetBreed(
        "dog:b", "Bravo", "dog", 8, {"gentle"}
    )

    finder = BreedFinder([heavy_match, eligible_nonmatch])

    results = getattr(finder, method_name)(
        ["playful"],
        species="dog",
        max_weight_kg=10,
    )

    assert [
        (breed.breed_id, score) for breed, score in results
    ] == [
        ("dog:b", 0),
    ]


@pytest.mark.parametrize("method_name", ["match_linear", "match_indexed"])
def test_no_preferences_returns_alphabetical_unscored_results(method_name):
    bravo = PetBreed("dog:b", "Bravo", "dog", 8, {"playful"})
    alpha = PetBreed("cat:a", "Alpha", "cat", 5, {"gentle"})
    heavy = PetBreed("dog:c", "Charlie", "dog", 20, {"quiet"})

    finder = BreedFinder([bravo, alpha, heavy])

    results = getattr(finder, method_name)(
        [],
        max_weight_kg=10,
    )

    assert [
        (breed.breed_id, score) for breed, score in results
    ] == [
        ("cat:a", None),
        ("dog:b", None),
    ]


def test_name_search_normalizes_and_preserves_duplicate_names():
    first = PetBreed(
        "dog:row:111", "Giant Schnauzer", "dog", 38, {"loyal"}
    )
    second = PetBreed(
        "dog:row:204", "Giant Schnauzer", "dog", 31, {"playful"}
    )
    unrelated = PetBreed(
        "cat:row:2", "Abyssinian", "cat", 4, {"gentle"}
    )

    finder = BreedFinder([second, unrelated, first])

    results = finder.search_by_name(" SCHNAUZER ")

    assert [breed.breed_id for breed in results] == [
        "dog:row:111",
        "dog:row:204",
    ]


def test_name_search_rejects_blank_query():
    finder = BreedFinder([])

    with pytest.raises(ValueError, match="blank"):
        finder.search_by_name("   ")


def test_name_search_returns_empty_list_when_not_found():
    breed = PetBreed("dog:a", "Alpha", "dog", 8, {"gentle"})
    finder = BreedFinder([breed])

    assert finder.search_by_name("no such breed") == []


def test_get_breed_returns_exact_record_and_rejects_unknown_id():
    first = PetBreed("dog:a", "Same Name", "dog", 38, {"loyal"})
    second = PetBreed("dog:b", "Same Name", "dog", 31, {"playful"})

    finder = BreedFinder([first, second])

    assert finder.get_breed("dog:a") is first
    assert finder.get_breed("dog:b") is second

    with pytest.raises(KeyError):
        finder.get_breed("dog:missing")


@pytest.mark.parametrize(
    "limit",
    [-5, 0, float("nan"), float("inf"), True, "10"],
)
def test_eligible_breeds_rejects_invalid_weight_limits(limit):
    finder = BreedFinder([])

    with pytest.raises(ValueError, match="Maximum weight"):
        finder.eligible_breeds(max_weight_kg=limit)


@pytest.mark.parametrize("method_name", ["match_linear", "match_indexed"])
def test_matching_returns_empty_when_no_breeds_are_eligible(method_name):
    breed = PetBreed("dog:a", "Alpha", "dog", 8, {"playful"})
    finder = BreedFinder([breed])

    results = getattr(finder, method_name)(
        ["playful"],
        species="dog",
        max_weight_kg=0.1,
    )

    assert results == []


@pytest.mark.parametrize("method_name", ["match_linear", "match_indexed"])
def test_matching_breaks_ties_by_name_species_and_id(method_name):
    breeds = [
        PetBreed("dog:z", "Same", "dog", 8, {"playful"}),
        PetBreed("dog:b", "Bravo", "dog", 8, {"playful"}),
        PetBreed("dog:a", "Same", "dog", 8, {"playful"}),
        PetBreed("cat:a", "Same", "cat", 5, {"playful"}),
        PetBreed("dog:c", "alpha", "dog", 8, {"playful"}),
    ]
    finder = BreedFinder(breeds)

    results = getattr(finder, method_name)(["playful"])

    assert [
        (breed.breed_id, score) for breed, score in results
    ] == [
        ("dog:c", 1),
        ("dog:b", 1),
        ("cat:a", 1),
        ("dog:a", 1),
        ("dog:z", 1),
    ]