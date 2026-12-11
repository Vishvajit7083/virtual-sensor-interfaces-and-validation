#!/usr/bin/env python3
"""
Virtual Sensor Interface Validator (Task 01)
Zero-dependency Python 3 script to:
1. Validate practice-data.csv against the virtual sensor interface spec.
2. Produce working-output.csv without mutating or silently replacing missing values.
3. Run validation test cases from synthetic-test-inputs.json and write validation-results.csv.
"""

import csv
import json
import re
from datetime import datetime
from pathlib import Path

SENSOR_SPECS = {
    "voltage": {"unit": "V", "min": 0.0, "max": 120.0},
    "current": {"unit": "A", "min": 0.0, "max": 100.0},
    "temperature": {"unit": "degC", "min": -40.0, "max": 125.0},
}

VALID_STATUSES = {"open", "pending", "closed"}
SAMPLE_ID_RE = re.compile(r"^(SAMPLE-\d{4}|SYNTH-[A-Z0-9-]+)$")
TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
REQUIRED_FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]


def validate_record(record: dict) -> dict:
    if not record or not isinstance(record, dict):
        return {"valid": False, "error": "ERR_NULL_OR_EMPTY", "unit": "", "threshold_exceeded": ""}

    # 1. Check required fields without silent replacement
    for field in REQUIRED_FIELDS:
        val = record.get(field)
        if val is None or (isinstance(val, str) and val.strip() == ""):
            return {"valid": False, "error": f"ERR_MISSING_FIELD:{field}", "unit": "", "threshold_exceeded": ""}

    # 2. Validate sample_id
    sample_id = str(record["sample_id"])
    if not SAMPLE_ID_RE.match(sample_id):
        return {"valid": False, "error": "ERR_INVALID_SAMPLE_ID", "unit": "", "threshold_exceeded": ""}

    # 3. Validate UTC ISO-8601 timestamp
    ts = str(record["timestamp"])
    if not TIMESTAMP_RE.match(ts):
        return {"valid": False, "error": "ERR_INVALID_TIMESTAMP", "unit": "", "threshold_exceeded": ""}
    try:
        datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return {"valid": False, "error": "ERR_INVALID_TIMESTAMP", "unit": "", "threshold_exceeded": ""}

    # 4. Validate sensor & resolve unit
    sensor = str(record["sensor"])
    if sensor not in SENSOR_SPECS:
        return {"valid": False, "error": "ERR_UNKNOWN_SENSOR", "unit": "", "threshold_exceeded": ""}
    spec = SENSOR_SPECS[sensor]

    # 5. Validate numeric value and threshold against physical bounds
    try:
        value = float(record["value"])
        threshold = float(record["threshold"])
    except (TypeError, ValueError):
        return {"valid": False, "error": "ERR_NON_NUMERIC", "unit": spec["unit"], "threshold_exceeded": ""}

    if not (spec["min"] <= value <= spec["max"]):
        return {"valid": False, "error": "ERR_VALUE_OUT_OF_RANGE", "unit": spec["unit"], "threshold_exceeded": ""}
    if not (spec["min"] <= threshold <= spec["max"]):
        return {"valid": False, "error": "ERR_THRESHOLD_OUT_OF_RANGE", "unit": spec["unit"], "threshold_exceeded": ""}

    # 6. Validate status enum
    status = str(record["status"])
    if status not in VALID_STATUSES:
        return {"valid": False, "error": "ERR_INVALID_STATUS", "unit": spec["unit"], "threshold_exceeded": ""}

    return {
        "valid": True,
        "error": "VALID",
        "unit": spec["unit"],
        "threshold_exceeded": str(value > threshold).lower(),
    }


def process_practice_data(input_csv: Path, output_csv: Path) -> tuple[int, int]:
    rows_out = []
    valid_count = 0
    invalid_count = 0

    with input_csv.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            res = validate_record(row)
            if res["valid"]:
                valid_count += 1
            else:
                invalid_count += 1
            out_row = dict(row)
            out_row["unit"] = res["unit"]
            out_row["threshold_exceeded"] = res["threshold_exceeded"]
            out_row["validation_status"] = res["error"]
            rows_out.append(out_row)

    fieldnames = REQUIRED_FIELDS + ["unit", "threshold_exceeded", "validation_status"]
    with output_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows_out)

    return valid_count, invalid_count


def run_test_cases(test_json: Path, results_csv: Path) -> None:
    data = json.loads(test_json.read_text(encoding="utf-8"))
    expected_map = {
        "T01": "VALID (unit=V, threshold_exceeded=false)",
        "T02": "REJECT (ERR_MISSING_FIELD:value; no silent imputation)",
        "T03": "REJECT (ERR_VALUE_OUT_OF_RANGE; voltage < 0 V)",
        "T04": "REJECT (ERR_UNKNOWN_SENSOR; pressure not allowed)",
    }

    rows = []
    for case in data["cases"]:
        tid = case["test_id"]
        res = validate_record(case["payload"])
        if res["valid"]:
            observed = f"VALID (unit={res['unit']}, threshold_exceeded={res['threshold_exceeded']})"
        else:
            observed = f"REJECT ({res['error']})"

        expected = expected_map.get(tid, "")
        passed = "PASS" if expected.startswith(observed.split(" ")[0]) and (
            res["error"] in expected if not res["valid"] else "VALID" in expected
        ) else "FAIL"

        rows.append({
            "test_id": tid,
            "test_case": case["test_case"],
            "expected": expected,
            "observed": observed,
            "pass_fail": passed,
            "evidence": f"payload={json.dumps(case['payload'])} -> result={json.dumps(res)}",
        })

    with results_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]
        )
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    valid_n, invalid_n = process_practice_data(Path("practice-data.csv"), Path("working-output.csv"))
    print(f"Processed practice-data.csv: valid={valid_n}, invalid={invalid_n}")
    run_test_cases(Path("synthetic-test-inputs.json"), Path("validation-results.csv"))
    print("Generated working-output.csv and validation-results.csv")