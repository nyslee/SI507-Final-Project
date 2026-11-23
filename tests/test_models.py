from models import PetBreed


def test_unknown_weight_allowed_without_limit():
    breed = PetBreed("dog:a", "A", "dog", None, {"playful"})

    assert breed.meets_weight_limit(None) is True


def test_unknown_weight_excluded_with_limit():
    breed = PetBreed("dog:a", "A", "dog", None, {"playful"})

    assert breed.meets_weight_limit(10) is False


def test_weight_limit_includes_boundary_and_excludes_heavier():
    at_limit = PetBreed("dog:a", "A", "dog", 10, set())
    above_limit = PetBreed("dog:b", "B", "dog", 10.1, set())

    assert at_limit.meets_weight_limit(10) is True
    assert above_limit.meets_weight_limit(10) is False


def test_matching_traits_normalizes_and_removes_duplicates():
    breed = PetBreed(
        "dog:a", "A", "dog", 8, {" Playful ", "GENTLE"}
    )

    result = breed.matching_traits(
        ["Playful", " intelligent ", "Playful", ""]
    )

    assert result == {"playful"}


def test_matching_traits_requires_whole_trait():
    breed = PetBreed("dog:a", "A", "dog", 8, {"inactive"})

    assert breed.matching_traits(["active"]) == set()