class PetBreed:
    """Represent one source record describing a dog or cat breed.

    Invariants for valid objects:
    - breed_id and name are nonblank strings.
    - species is 'dog' or 'cat'.
    - male_weight_kg is None or a positive, finite number.
    - temperament contains distinct, nonblank, lowercase traits
      without surrounding whitespace.

    Construction normalizes temperament traits. The CSV loader
    validates names, species, and weights for source records.

    Treat attributes as read-only after creating a BreedFinder;
    changing IDs or traits would invalidate its indexes.
    """
    def __init__(self, breed_id, name, species, male_weight_kg, temperament):
        self.breed_id = breed_id
        self.name = name
        self.species = species
        self.male_weight_kg = male_weight_kg
        self.temperament = {
            trait.strip().lower()
            for trait in temperament
            if trait.strip()
        }

    def meets_weight_limit(self, max_weight_kg):
        """Return whether this breed meets the optional weight limit.

        With no limit, allow any recorded weight, including unknown.
        With a limit, require a known weight at or below the limit.
        """
        if max_weight_kg is None:
            return True

        if self.male_weight_kg is None:
            return False

        return self.male_weight_kg <= max_weight_kg

    def matching_traits(self, preferred_traits):
        """Return distinct traits shared with normalized temperament."""
        normalized_preferences = {
            trait.strip().lower()
            for trait in preferred_traits
            if trait.strip()
        }

        return self.temperament & normalized_preferences