#ifndef VIRTUAL_SENSOR_H
#define VIRTUAL_SENSOR_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define VS_SAMPLE_ID_MAX_LEN 32
#define VS_TIMESTAMP_LEN     21 /* "YYYY-MM-DDTHH:MM:SSZ\0" */

typedef enum {
    VS_SENSOR_VOLTAGE = 0,
    VS_SENSOR_CURRENT = 1,
    VS_SENSOR_TEMPERATURE = 2
} vs_sensor_t;

typedef enum {
    VS_UNIT_VOLTS = 0,   /* "V" */
    VS_UNIT_AMPS = 1,    /* "A" */
    VS_UNIT_CELSIUS = 2  /* "degC" */
} vs_unit_t;

typedef enum {
    VS_STATUS_OPEN = 0,
    VS_STATUS_PENDING = 1,
    VS_STATUS_CLOSED = 2
} vs_status_t;

typedef enum {
    VS_OK = 0,
    VS_ERR_NULL_OR_EMPTY = -1,
    VS_ERR_INVALID_FORMAT = -2,
    VS_ERR_UNKNOWN_SENSOR = -3,
    VS_ERR_OUT_OF_RANGE = -4,
    VS_ERR_INVALID_STATUS = -5
} vs_err_t;

typedef struct {
    char sample_id[VS_SAMPLE_ID_MAX_LEN];
    char timestamp[VS_TIMESTAMP_LEN];
    vs_sensor_t sensor;
    double value;
    double threshold;
    vs_status_t status;
    bool has_value;      /* Must be true; missing values are never silently defaulted */
    bool has_threshold;  /* Must be true; missing values are never silently defaulted */
} vs_sample_t;

typedef struct {
    vs_unit_t unit;
    bool threshold_exceeded;
    vs_err_t error_code;
} vs_eval_result_t;

vs_err_t vs_get_unit(vs_sensor_t sensor, vs_unit_t *out_unit);
const char *vs_unit_to_str(vs_unit_t unit);
vs_err_t vs_validate_and_evaluate(const vs_sample_t *sample, vs_eval_result_t *result);

#ifdef __cplusplus
}
#endif

#endif /* VIRTUAL_SENSOR_H */