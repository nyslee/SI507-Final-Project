# AI Assistance Log

## Earlier planning sessions — retrospective summary

### Request
I asked ChatGPT to suggest SI 507 project ideas and identify possible datasets.

### Decisions
I selected the dog breed finder as my preferred idea, with NBA and
laptop comparison tools as alternatives. After inspecting the supplied
dog and cat CSV files, we expanded the planned project to a Pet Breed
Finder using shared fields.

### Changes and reasoning
We adjusted the proposed features to match the actual dataset.
For example, we will use recorded temperament traits rather than
inventing an energy-level rating. 

### Session dates — retrospective summary

| Date | Work |
|---|---|
| October 12, 2026 | Explored project ideas and created/submitted the proposal. |
| November 20, 2026 | Confirmed and adjusted the project plan and began setup. |
| November 21-23, 2026 | Implemented and tested the project, built the interface, benchmarked algorithms, and updated documentation. |

The earlier session dates and activities were reconstructed from
my recollection and proposal submission date.

## 11-21-2026 - 11-23-2026: Data review, setup, and matching specification

### Request
I asked ChatGPT to inspect the datasets, explain the rubric, guide
project setup, and help define matching rules and an algorithm comparison.

### Kept
- Integration of dog and cat records through shared fields.
- Species and optional maximum weight as required conditions.
- One point per distinct matching temperament trait.
- Zero-score fallback results only when no eligible breed scores positively.
- Alphabetical tie-breaking.
- A planned comparison between linear scanning and a temperament trait index.
- Draft wording for SPEC.md.

### Clarified or changed
- Breeds with unknown weight are excluded when a weight limit is set.
- A breed exactly at the weight limit is included.
- Duplicate preferences count once rather than increasing a trait's weight.
- Partial matches remain eligible, so trait matching uses union rather
  than requiring every preferred trait.
- Price filtering is deferred because the currency has not been verified.

### Verification and current status
I worked through small examples to check the matching rules.
I created and activated a virtual environment and placed both CSV
files in the data folder. SPEC.md is saved in the project root.
No project implementation or performance benchmark has been run yet.

### Implementation and verification update

With ChatGPT's guidance, I added:
- PetBreed methods for weight eligibility and trait matching.
- CSV parsing and loading functions.
- BreedFinder with a temperament index.
- Linear-scan and indexed matching methods.
- Pytest tests for cleaning, filtering, indexing, ranking, and fallback.

The loader detected conflicting Giant Schnauzer records. I retained
both using species-and-row IDs rather than silently overwriting one.

All 27 tests passed locally. Both matching methods also returned
identical IDs, scores, and ordering for a real-data query selecting
dogs weighing at most 10 kg with Playful and Intelligent preferences.
That query returned 63 records.

These checks establish correctness for the tested cases. Performance
has not yet been measured.

### Interface, benchmarking, and final verification update

With ChatGPT's guidance, I added name searching, exact-ID retrieval,
and a Streamlit interface with three interaction modes:
Find a Match, Search Breeds, and Compare Breeds.

I kept separate source records for duplicate breed names and added
messages explaining that their conflicting characteristics remain
unresolved.

I added tests for validation, searching, retrieval, empty results,
and tie-breaking. All 44 tests passed.

I benchmarked linear and indexed matching on all 317 records.
Both returned identical ordered IDs and scores for all four queries.
Indexed matching was faster for the tested trait queries; performance
was similar without preferences. These measurements do not establish
performance on larger datasets.

I kept the measured results and limitations in SPEC.md so the
performance claims reflect what was actually tested.

## 2026-12-04 — Submission preparation and fresh-clone verification

### Request
I asked ChatGPT to review the updated submission requirements,
help draft the proposal/check-in, and guide final-project verification.

### Kept and reasoning
I kept the existing project design and used actual pytest output
as progress evidence. I stated A as my target grade, while recognizing
that the final rubric assessment depends on the submitted evidence.

I followed the fresh-clone verification process to check that the
repository works independently of my original project folder.

### Verification
I cloned the GitHub repository into a new folder, created a new
virtual environment, and installed dependencies from requirements.txt.
All 44 tests passed. The Streamlit app loaded 250 dog records and
67 cat records, and all three interaction modes worked.