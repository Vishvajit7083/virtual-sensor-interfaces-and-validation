# Simulated Sensor Monitor — Task 01: Define Interfaces

## 1. Overview
This deliverable defines the virtual sensor interface, physical units, validation rules, and reproducible test workflow for the simulated sensor monitor project. All inputs are synthetic practice records.

## 2. Tools & Environment
- **Language / Runtime:** Python 3.10+ (standard library only: `csv`, `json`, `re`, `datetime`, `pathlib`)
- **Schema / Embedded Interface:** JSON Schema Draft 2020-12 (`sensor-interface.schema.json`) and C99/C11 header (`virtual_sensor.h`)
- **Environment:** Local sandbox only; no external APIs, credentials, or production systems accessed.

## 3. Input Assumptions (Recorded Prior to Processing)
1. **Synthetic Data Only:** All 24 records in `practice-data.csv` (`SAMPLE-0001` to `SAMPLE-0024`) and `mock-input.json` are fictional practice samples.
2. **Unit Assignment:** `data-dictionary.csv` does not specify physical units for `value` or `threshold`. Based on the three observed sensor channels, units are standardized as:
   - `voltage` -> Volts (`V`), valid range `[0, 120] V`
   - `current` -> Amperes (`A`), valid range `[0, 100] A`
   - `temperature` -> Degrees Celsius (`degC`), valid range `[-40, 125] degC`
3. **No Silent Imputation:** Missing or blank fields are explicitly rejected (`ERR_MISSING_FIELD`) rather than replaced with `0` or default values.
4. **Independence of `status`:** Inspection of `practice-data.csv` shows `status` (`open`, `pending`, `closed`) does not strictly correlate with `value > threshold` (e.g., `SAMPLE-0009` has `73 > 50` with `status=closed`). Therefore, `status` is validated as an enum and not coupled to `threshold_exceeded`.
5. **Identifier Preservation:** `sample_id` must be preserved as text (`SAMPLE-0001`, etc.).

## 4. Original-to-Output Workflow & Explanation of Changes
1. **Original Input:** `practice-data.csv` (24 records, 6 fields) is kept completely unmodified.
2. **Validation & Enrichment:** `validate_interface.py` reads `practice-data.csv`, enforces every rule in `interface-spec.md`, and writes `working-output.csv`.
3. **Explanation of Changes:** No original values or field names were altered. Three derived columns were appended to `working-output.csv`:
   - `unit`: Assigned physical unit (`V`, `A`, or `degC`).
   - `threshold_exceeded`: Boolean evaluation of `value > threshold` (13 `true`, 11 `false` across the 24 practice records).
   - `validation_status`: Validation outcome (`VALID` for all 24 records).

## 5. How to Reproduce
Place all files in the same directory and run:
```bash
python3 validate_interface.py