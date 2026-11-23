"""Search and match pet breed records."""
import math

class BreedFinder:
    """Manage breed records and a temperament index.

    Invariants:
    - Every breeds dictionary key equals its breed's ID.
    - Duplicate IDs are rejected rather than overwritten.
    - Each indexed trait maps to exactly the IDs of breeds
      containing that normalized trait.

    Rebuild the finder if breed IDs or temperaments change.
    """

    def __init__(self, breeds):
        self.breeds = {}
        self.trait_index = {}

        for breed in breeds:
            if breed.breed_id in self.breeds:
                raise ValueError(f"Duplicate breed ID: {breed.breed_id}")

            self.breeds[breed.breed_id] = breed

            for trait in breed.temperament:
                normalized_trait = trait.strip().lower()

                if not normalized_trait:
                    continue

                if normalized_trait not in self.trait_index:
                    self.trait_index[normalized_trait] = set()

                self.trait_index[normalized_trait].add(breed.breed_id)

    def eligible_breeds(self, species=None, max_weight_kg=None):
        """Return records satisfying the species and weight conditions.

        species=None allows both dogs and cats.
        Otherwise, species must be 'dog' or 'cat'.
        """
        if species not in {None, "dog", "cat"}:
            raise ValueError("Species must be 'dog', 'cat', or None.")

        if max_weight_kg is not None:
            if (
                isinstance(max_weight_kg, bool)
                or not isinstance(max_weight_kg, (int, float))
                or not math.isfinite(max_weight_kg)
                or max_weight_kg <= 0
            ):
                raise ValueError(
                    "Maximum weight must be a positive, finite number."
                )

        eligible = []

        for breed in self.breeds.values():
            if species is not None and breed.species != species:
                continue

            if not breed.meets_weight_limit(max_weight_kg):
                continue

            eligible.append(breed)

        return eligible

    def match_linear(self, preferred_traits, species=None, max_weight_kg=None):
        """Return (breed, score) tuples using a linear scan.

        Scores count distinct matching traits. Return positive matches
        when available; otherwise return all eligible records at zero.
        With no preferences, scores are None.
        """
        preferences = {
            trait.strip().lower()
            for trait in preferred_traits
            if trait.strip()
        }

        eligible = self.eligible_breeds(species, max_weight_kg)

        if not preferences:
            return [
                (breed, None)
                for breed in sorted(
                    eligible,
                    key=lambda breed: (
                        breed.name.lower(),
                        breed.species,
                        breed.breed_id,
                    ),
                )
            ]

        results = []

        for breed in eligible:
            score = len(breed.matching_traits(preferences))
            results.append((breed, score))

        positive_matches = [
            result for result in results if result[1] > 0
        ]

        if positive_matches:
            results = positive_matches

        return sorted(
            results,
            key=lambda result: (
                -result[1],
                result[0].name.lower(),
                result[0].species,
                result[0].breed_id,
            ),
        )

    def match_indexed(self, preferred_traits, species=None, max_weight_kg=None):
        """Return (breed, score) tuples using the temperament index.

        Follow the same filtering, scoring, fallback, and ordering
        rules as match_linear.
        """
        preferences = {
            trait.strip().lower()
            for trait in preferred_traits
            if trait.strip()
        }

        eligible = self.eligible_breeds(species, max_weight_kg)

        if not preferences:
            return [
                (breed, None)
                for breed in sorted(
                    eligible,
                    key=lambda breed: (
                        breed.name.lower(),
                        breed.species,
                        breed.breed_id,
                    ),
                )
            ]

        eligible_ids = {breed.breed_id for breed in eligible}
        scores = {}

        for trait in preferences:
            for breed_id in self.trait_index.get(trait, set()):
                if breed_id in eligible_ids:
                    scores[breed_id] = scores.get(breed_id, 0) + 1

        if scores:
            results = [
                (self.breeds[breed_id], score)
                for breed_id, score in scores.items()
            ]
        else:
            results = [(breed, 0) for breed in eligible]

        return sorted(
            results,
            key=lambda result: (
                -result[1],
                result[0].name.lower(),
                result[0].species,
                result[0].breed_id,
            ),
        )

    def search_by_name(self, query):
        """Return breeds whose names contain the query.

        Ignore capitalization and surrounding whitespace.
        Reject blank queries. Preserve same-name source records.
        """
        query = query.strip().lower()

        if not query:
            raise ValueError("Search query must not be blank.")

        matches = [
            breed
            for breed in self.breeds.values()
            if query in breed.name.lower()
        ]

        return sorted(
            matches,
            key=lambda breed: (
                breed.name.lower(),
                breed.species,
                breed.breed_id,
            ),
        )

    def get_breed(self, breed_id):
        """Return the breed with this exact ID.

        Raise KeyError if the ID does not exist.
        """
        return self.breeds[breed_id]