# OBS-SPEC-XXXX — Observability Specification

## 1. Scope
- Components:
- Request/job flow:
- Applicable environment:

## 2. Structured Logging
| Event | Required fields | Level | Output |
|---|---|---|---|
| Request received | trace_id, operation | INFO | stdout/file |
| Operation completed | trace_id, duration_ms, status | INFO | stdout/file |
| Dependency call | trace_id, dependency, duration_ms | INFO | stdout/file |
| Error | trace_id, error_code, component | ERROR | stdout/file |

## 3. Metrics (Prometheus Standard)
| Metric name | Type | Labels | Description |
|---|---|---|---|
| app_requests_total | Counter | status, operation | Total requests |
| app_request_duration_seconds | Histogram | operation | Request duration |
| app_errors_total | Counter | error_type | Total errors |

## 4. Tracing
- Trace ID creation:
- Propagation rules:
- Correlation with logs:

## 5. Data Restrictions
- Fields that must not be logged:
- Redaction/masking:

## 6. Non-applicable Items
- Item:
- Reason:
- Alternative diagnostic mechanism:
