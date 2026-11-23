"""Streamlit interface for the Pet Breed Finder."""

from pathlib import Path

import streamlit as st

from data_loader import load_breeds
from finder import BreedFinder


st.set_page_config(page_title="Pet Breed Finder", page_icon="🐾")

PROJECT_DIR = Path(__file__).resolve().parent

dogs = load_breeds(
    PROJECT_DIR / "data" / "dog_breed_characteristics.csv", "dog"
)
cats = load_breeds(
    PROJECT_DIR / "data" / "cat_breed_characteristics.csv", "cat"
)
finder = BreedFinder(dogs + cats)

st.title("🐾 Pet Breed Finder")
st.write("Explore dog and cat breeds and find recorded traits you prefer.")
st.caption(
    "Breed descriptions do not guarantee an individual animal's "
    "characteristics. Weight refers to the dataset's recorded male weight."
)

st.write(f"Loaded {len(dogs)} dog records and {len(cats)} cat records.")

match_tab, search_tab, compare_tab = st.tabs(
    ["Find a Match", "Search Breeds", "Compare Breeds"]
)

with match_tab:
    st.header("Find a Match")

    species_label = st.selectbox(
        "Species",
        ["Either", "Dog", "Cat"],
    )
    species = {
        "Either": None,
        "Dog": "dog",
        "Cat": "cat",
    }[species_label]

    use_weight_limit = st.checkbox("Set a maximum male weight")

    max_weight = None
    if use_weight_limit:
        max_weight = st.number_input(
            "Maximum recorded male weight (kg)",
            min_value=0.1,
            value=10.0,
            step=0.5,
        )

    preferred_traits = st.multiselect(
        "Preferred temperament traits",
        options=sorted(finder.trait_index),
        help="Each selected trait contributes one point when matched.",
    )

    results = finder.match_indexed(
        preferred_traits,
        species=species,
        max_weight_kg=max_weight,
    )

    if not results:
        st.info("No records meet your species and weight requirements.")
    else:
        if not preferred_traits:
            st.info("No traits selected. Showing eligible records alphabetically.")
        elif results[0][1] == 0:
            st.info(
                "No eligible records match your selected traits. "
                "Showing zero-score fallback results."
            )

        st.write(f"{len(results)} records found.")

        rows = []
        for breed, score in results:
            row = {
                "Breed": breed.name,
                "Species": breed.species,
                "Male weight (kg)": breed.male_weight_kg,
                "Temperament": ", ".join(sorted(breed.temperament)),
                "Record ID": breed.breed_id,
            }

            if score is not None:
                row["Matching traits"] = ", ".join(
                    sorted(breed.matching_traits(preferred_traits))
                )
                row["Score"] = score

            rows.append(row)

        has_conflicting_name = any(
            sum(
                other.name.lower() == breed.name.lower()
                and other.species == breed.species
                for other in finder.breeds.values()
            ) > 1
            for breed, score in results
        )

        if has_conflicting_name:
            st.warning(
                "At least one result has another source record with the "
                "same breed name and species. Their characteristics may "
                "differ. Use Search Breeds to find all same-name records."
            )

        st.dataframe(rows, hide_index=True)

with search_tab:
    st.header("Search Breeds")

    query = st.text_input(
        "Enter all or part of a breed name",
        placeholder="For example: schnauzer",
    )

    if query.strip():
        matches = finder.search_by_name(query)

        if not matches:
            st.info("No breed names match your search.")
        else:
            st.write(f"{len(matches)} records found.")

            for breed in matches:
                label = (
                    f"{breed.name} — {breed.species.title()} "
                    f"({breed.breed_id})"
                )

                with st.expander(label):
                    st.write(
                        "Recorded male weight:",
                        (
                            f"{breed.male_weight_kg:g} kg"
                            if breed.male_weight_kg is not None
                            else "Unknown"
                        ),
                    )
                    st.write(
                        "Temperament:",
                        ", ".join(sorted(breed.temperament)) or "Unknown",
                    )

                    same_name_records = [
                        other
                        for other in finder.breeds.values()
                        if other.name.lower() == breed.name.lower()
                        and other.species == breed.species
                    ]

                    if len(same_name_records) > 1:
                        st.warning(
                            "The source contains multiple records for this "
                            "breed name. Their characteristics may differ; "
                            "the conflict has not been resolved."
                        )
    else:
        st.info("Enter a breed name to begin searching.")

with compare_tab:
    st.header("Compare Breeds")

    breed_ids = sorted(
        finder.breeds,
        key=lambda breed_id: (
            finder.get_breed(breed_id).name.lower(),
            finder.get_breed(breed_id).species,
            breed_id,
        ),
    )

    def breed_label(breed_id):
        breed = finder.get_breed(breed_id)
        return (
            f"{breed.name} — {breed.species.title()} "
            f"({breed.breed_id})"
        )

    if len(breed_ids) < 2:
        st.info("At least two records are needed for comparison.")
    else:
        first_id = st.selectbox(
            "First breed",
            options=breed_ids,
            format_func=breed_label,
            key="compare_first",
        )

        second_id = st.selectbox(
            "Second breed",
            options=[
                breed_id for breed_id in breed_ids
                if breed_id != first_id
            ],
            format_func=breed_label,
            key="compare_second",
        )

        first = finder.get_breed(first_id)
        second = finder.get_breed(second_id)

        for column, breed in zip(st.columns(2), [first, second]):
            with column:
                st.subheader(breed.name)
                st.write("Species:", breed.species.title())
                st.write(
                    "Recorded male weight:",
                    (
                        f"{breed.male_weight_kg:g} kg"
                        if breed.male_weight_kg is not None
                        else "Unknown"
                    ),
                )
                st.write(
                    "Temperament:",
                    ", ".join(sorted(breed.temperament)) or "Unknown",
                )
                st.caption(f"Record ID: {breed.breed_id}")

        shared_traits = first.temperament & second.temperament

        st.subheader("Shared recorded traits")
        st.write(
            ", ".join(sorted(shared_traits))
            or "No shared traits recorded."
        )

        if (
            first.name.lower() == second.name.lower()
            and first.species == second.species
        ):
            st.warning(
                "These are separate source records for the same breed name. "
                "Their conflicting information has not been resolved."
            )