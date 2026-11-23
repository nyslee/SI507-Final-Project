# Pet Breed Finder Specification

## Purpose

The Pet Breed Finder helps users explore dog and cat breeds using
recorded breed characteristics. Users can search for a breed, find
breeds matching their preferences, and compare breeds side by side.

Results describe the source dataset's breed-level characteristics.
They do not guarantee the characteristics of an individual animal.

## Data Sources

Source: Pet Breed Characteristics dataset on Kaggle.
https://www.kaggle.com/datasets/rturley/pet-breed-characteristics

Files:
- data/dog_breed_characteristics.csv
- data/cat_breed_characteristics.csv

Initial shared fields:
- BreedName: breed name.
- MaleWtKg: recorded male weight in kilograms.
- Temperment: comma-separated temperament traits.

Species is assigned from the source file: dog or cat.
The original CSV files are preserved without modification.

## Matching Rules

1. Species selection allows dogs, cats, or both.
2. An optional maximum weight includes breeds at or below the limit.
3. When a weight limit is set, breeds with missing weight are excluded.
4. Without a weight limit, breeds with missing weight remain eligible.
5. Each distinct preferred temperament trait earns one point when matched.
6. Trait matching ignores capitalization and surrounding whitespace.
7. Duplicate selected traits do not earn additional points.
8. If any eligible breeds score above zero, return only positive-score breeds.
9. If all eligible breeds score zero, return them as clearly labeled fallback results.
10. Sort scored results by descending score, then breed name
    alphabetically, ignoring capitalization, then species, then breed ID.
11. With no preferred traits, return eligible breeds without scores,
    ordered by lowercase breed name, then species, then breed ID.
12. If no breeds satisfy the required conditions, return an empty result
    with an explanatory message.

## Planned Interaction Modes

1. Search for a breed and view its details.
2. Find breeds matching species, weight, and temperament preferences.
3. Compare two breeds side by side.

## Data Structure and Algorithm Decision

### Chosen approach: temperament trait index

Store breeds in a dictionary keyed by unique breed ID.
Build a second dictionary mapping each normalized temperament
trait to a set of breed IDs.

For example:
- playful -> {dog:a, dog:b}
- intelligent -> {dog:b, cat:c}

For selected traits, visit their indexed sets and count one point
per distinct matching trait for each breed. Apply species and weight
requirements before deciding whether positive-score matches exist.

Combine matches across traits using union, not intersection:
a breed matching only one preferred trait is still a valid match.

If no eligible breed has a positive score, return all eligible
breeds as zero-score fallback results. With no selected traits,
return eligible breeds alphabetically without scores.

### Alternative: linear scan

Visit every breed, apply the required conditions, and check each
selected trait against that breed's set of normalized traits.

Both approaches must return identical breeds, scores, and ordering.

### Why compare these approaches?

The index can avoid checking every breed against every selected
trait during repeated searches. It requires additional memory and
an initial construction step.

The dataset is small, so the index may not be faster in practice.
Benchmarks will measure query time and index construction time
separately. Performance improvements are not guaranteed.

### Expected complexity

Let:
- n = number of breeds.
- t = total number of distinct breed-trait associations.
- p = number of distinct selected traits.
- m = total entries visited across the selected traits' indexed sets.
- r = number of returned breeds.

Assume average O(1) dictionary lookup and set membership.

Linear scan:
- Query before sorting: O(n * (p + 1)).
- Sorting results: O(r log r).

Trait index:
- Build index: O(n + t).
- Additional index storage: O(t).
- Query before sorting: O(n + p + m), including eligibility checks.
- Sorting results: O(r log r).

Common traits may make the indexed approach visit many records.
The index does not guarantee a better worst-case query bound.

## Falsification Line

The matching contract is broken if either approach returns a breed
that violates a required condition, assigns an incorrect distinct-trait
score, applies fallback incorrectly, or produces results inconsistent
with the specified ordering.

## Data Cleaning and Record Identity

- Strip surrounding whitespace from breed names.
- Assign species from the source file.
- Convert nonblank weights to positive, finite floating-point numbers.
- Represent blank weights as None.
- Reject invalid nonblank weights with ValueError.
- Split temperament descriptions at commas, strip whitespace,
  lowercase traits, remove blanks, and remove duplicate traits.
- Require BreedName, MaleWtKg, and Temperment columns.
- Reject records with blank breed names.

Each source record receives an ID using species and CSV row number,
for example dog:row:111. These IDs depend on the original file order
and are not permanent identifiers across dataset revisions.

The dog file contains conflicting Giant Schnauzer records at CSV
rows 111 and 204, including different weights and temperaments.
Both are retained as separate source records. The system does not
claim to have resolved this conflict. Search, matching, and comparison
displays must distinguish these records by ID.

## Input Validation

- Species must be "dog", "cat", or None, where None allows both.
- Maximum weight must be None or a positive, finite Python int
  or float. Boolean values and strings are rejected.
- Invalid species or maximum weight raises ValueError.
- Name searches ignore capitalization and surrounding whitespace.
- Blank name searches raise ValueError.
- Name searches use substring matching and preserve same-name records.
- Retrieving an unknown breed ID raises KeyError.

## Measured Performance

Both algorithms use breed traits normalized during object creation.

On the local development machine, using 317 source records:

| Query | Linear ms/query | Indexed ms/query |
|---|---:|---:|
| Two traits, dogs at most 10 kg | 0.0562 | 0.0432 |
| One trait, either species | 0.1073 | 0.0453 |
| No preferences | 0.0606 | 0.0618 |
| Unmatched trait fallback | 0.1510 | 0.0835 |

Finder construction, including the breed dictionary and temperament
index, took 0.3068 ms per build.

Method: median of five batches of 500 calls each, using timeit.
Query timings include filtering and sorting, but exclude CSV loading
and finder construction. Both algorithms returned identical ordered
IDs and scores for each benchmark query.

The indexed implementation was faster on the tested trait queries.
With no preferences, the methods performed similarly.

These are implementation-level measurements: the linear method still
normalizes preferences within each call to matching_traits. The timing
difference therefore cannot be attributed solely to the index.

Both methods are fast on this small dataset. These measurements do
not establish performance at larger scales or demonstrate a better
worst-case bound. Results depend on the machine and query.

## Complexity of Other Operations

Assuming bounded text lengths and average O(1) dictionary lookups:

- CSV loading and trait normalization: O(n + t), where n is the
  number of records and t is the total number of breed-trait
  associations.
- Species and weight filtering: O(n).
- Name search: O(n + k log k), where k is the number of matching
  records. This includes scanning names and sorting matches.
- Exact breed-ID lookup: average O(1).
- Comparing temperament sets: O(min(a, b)), where a and b are
  the numbers of traits in the two records. Sorting the shared
  traits for display adds O(s log s), where s is their count.

These bounds describe the core data operations. Streamlit rendering
and duplicate-name warning checks are separate interface costs.