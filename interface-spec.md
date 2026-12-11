# Virtual Sensor Monitor — Interface Specification (v1.0)

**Project:** Simulated Sensor Monitor (Curriculum V2 / Task 01)  
**Data Classification:** Synthetic / Fictional Practice Data Only  

## 1. Purpose & Scope
This document defines the virtual sensor data and programming interface for the simulated sensor monitor. It establishes field names, data types, physical units, validation constraints, error-handling rules, and embedded hardware abstraction boundaries.

---

## 2. Input Data Contract & Units

All six input fields from `practice-data.csv` and `data-dictionary.csv` are preserved with their exact names. Missing or empty values are **never** silently replaced or imputed; records with missing required fields are rejected with an explicit error code.

| Field | Type | Format / Constraints | Unit | Missing-Value Policy | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `sample_id` | `string` | Regex: `^SAMPLE-\d{4}$` (or `^SYNTH-[A-Z0-9-]+$` for test vectors); preserve as text | `N/A` (text ID) | Reject (`ERR_MISSING_FIELD`) | Unique synthetic sample identifier. Must not be cast to integer. |
| `timestamp` | `string` | ISO-8601 UTC: `YYYY-MM-DDTHH:MM:SSZ` | `UTC` | Reject (`ERR_MISSING_FIELD` / `ERR_INVALID_TIMESTAMP`) | Sample acquisition timestamp in UTC. |
| `sensor` | `string` (enum) | Allowed: `"voltage"`, `"current"`, `"temperature"` (case-sensitive) | `N/A` (selector) | Reject (`ERR_UNKNOWN_SENSOR`) | Virtual sensor channel type. |
| `value` | `number` (integer/float) | Finite numeric value; per-sensor physical bounds apply (see §3) | Sensor-dependent (`V`, `A`, `degC`) | Reject (`ERR_MISSING_FIELD` / `ERR_OUT_OF_RANGE`) | Measured virtual sensor reading. |
| `threshold` | `number` (integer/float) | Finite numeric value; must lie within `[min, max]` of the corresponding sensor | Matches `value` unit (`V`, `A`, `degC`) | Reject (`ERR_MISSING_FIELD` / `ERR_INVALID_THRESHOLD`) | Alert/monitor comparison threshold. |
| `status` | `string` (enum) | Allowed: `"open"`, `"pending"`, `"closed"` | `N/A` (state enum) | Reject (`ERR_INVALID_STATUS`) | Workflow/monitoring ticket state associated with the sample. |

---

## 3. Virtual Sensor Channels, Units & Operational Bounds

Because `data-dictionary.csv` labels `value` and `threshold` as fictional practice numbers without physical units, this interface standardizes engineering units per sensor channel as follows:

| `sensor` Enum | Physical Quantity | Standard Unit | Symbol | Valid Operating Range (`value` & `threshold`) | Practice Data Observed Range |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `voltage` | Electric Potential | Volts | `V` | `0.0` to `120.0 V` | `value`: 19–87, `threshold`: 48–60 |
| `current` | Electric Current | Amperes | `A` | `0.0` to `100.0 A` | `value`: 9–72, `threshold`: 40–57 |
| `temperature` | Temperature | Degrees Celsius | `degC` | `-40.0` to `125.0 degC` | `value`: 6–92, `threshold`: 40–59 |

### Derived Output Fields (Additive Only)
When transforming raw input records into `working-output.csv`, original columns remain unmodified and the following derived columns are appended:
- `unit` (`string`): Resolved physical unit (`V`, `A`, or `degC`).
- `threshold_exceeded` (`boolean`): `true` if `value > threshold`, else `false`.
- `validation_status` (`string`): `VALID` if all schema and constraint checks pass, else `INVALID:<ERROR_CODE>`.

---

## 4. Virtual Sensor Embedded Interface (HAL / Driver Contract)

The virtual sensor subsystem exposes a deterministic C interface (`virtual_sensor.h`) for firmware simulation:

- **`vs_init(vs_channel_t ch, vs_unit_t *out_unit)`**: Initializes a virtual sensor channel (`VS_SENSOR_VOLTAGE`, `VS_SENSOR_CURRENT`, `VS_SENSOR_TEMPERATURE`) and outputs its unit.
- **`vs_read_sample(const vs_sample_t *in_sample, vs_eval_result_t *out_result)`**: Validates all fields of an incoming sample without mutating missing values, checks physical bounds, evaluates `value > threshold`, and returns a status code (`VS_OK` or explicit `vs_err_t`).
- **`vs_unit_to_str(vs_unit_t unit)`**: Maps unit enum to `"V"`, `"A"`, or `"degC"`.

### Error Codes
| Code | Meaning |
| :--- | :--- |
| `VS_OK` (0) | Sample valid and evaluated successfully. |
| `VS_ERR_NULL_OR_EMPTY` (-1) | Null pointer, empty payload, or missing/blank required field. |
| `VS_ERR_INVALID_FORMAT` (-2) | Invalid `sample_id` or non-UTC ISO-8601 `timestamp`. |
| `VS_ERR_UNKNOWN_SENSOR` (-3) | `sensor` is not one of `voltage`, `current`, `temperature`. |
| `VS_ERR_OUT_OF_RANGE` (-4) | `value` or `threshold` violates sensor physical bounds (e.g., negative voltage). |
| `VS_ERR_INVALID_STATUS` (-5) | `status` is not one of `open`, `pending`, `closed`. |