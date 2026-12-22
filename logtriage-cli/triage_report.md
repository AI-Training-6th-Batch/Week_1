# Log triage report

## Files read
- `scanner_2026-11-03.log`
- `scanner_2026-11-04.log`
- `sorter_2026-11-03.log`
- `sorter_2026-11-04.log`
- `wms-api_2026-11-03.log`
- `wms-api_2026-11-04.log`

## Parsing summary

| Metric | Count |
|---|---:|
| Lines read | 77110 |
| Valid records | 76547 |
| malformed lines | 563 |

## Top errors

| Component | Error code | Count |
|---|---|---:|
| wms-api.http | HTTP_500 | 387 |
| sorter.CV-04 | JAM_DETECTED | 133 |
| scanner.DOCK-3 | DEVICE_OFFLINE | 16 |
| scanner.DOCK-2 | DEVICE_OFFLINE | 13 |
| sorter.CV-05 | JAM_DETECTED | 10 |

## Bursts

Detection settings: 5-minute windows, threshold of 20 events (WARN or worse).

| Component | Start | End | Count |
|---|---|---|---:|
| scanner.DOCK-3 | 2026-11-03 09:30 | 2026-11-03 11:00 | 695 |
| wms-api.http | 2026-11-03 16:30 | 2026-11-03 17:15 | 308 |
| sorter.CV-04 | 2026-11-03 14:00-14:20 | 123 |

## API latency (ms)

| Metric | Value |
|---|---:|
| Number of measurements | 32727 |
| Minimum | 20.0 |
| Mean | 208.8 |
| P95 | 294.0 |
| Maximum | 2999.0 |

## Incident analysis and recommended actions

### scanner.DOCK-3
- **Observation:** On 3 November, scanner.DOCK-3 recorded 730 NO_READ warnings. The burst detector identified 695 qualifying WARN-or-worse events across the affected windows. This indicates possible scanner reading or device reliability problems.
- **Recommended action:** Inspect scanner condition, camera cleanliness, lighting, parcel positioning, and device connectivity.

### wms-api.http
- **Observation:** Following the 2.14.0 deployment, the `/label` endpoint recorded 290 HTTP 500 errors during the incident period. The supplied incident evidence identifies a KeyError involving `consignee_postcode`. The burst detector identified 308 qualifying WARN-or-worse events across the affected windows.
- **Recommended action:** Review deployment changes, application exceptions, the `/label` endpoint, and database or dependent services.

### sorter.CV-04
- **Observation:** On 3 November, sorter.CV-04 recorded 121 JAM_DETECTED events during the 14:00-14:20 incident period. The median dwell time was 6,359 ms (approximately 6.4 seconds). The burst detector identified 123 qualifying WARN-or-worse events across the affected windows.
- **Recommended action:** Inspect the conveyor, review parcel flow, and check maintenance records.

## Malformed line examples

- `2026-11-03 06:11`
- `2026-11-03 06:15:21,432 | INFO | scann`
- `2026-11-03`
- `##@@ garbled frame ##   `
- `2026-11-03 08:13:06,814 | INFO | sca`

## Limitations

- Malformed lines are excluded from valid-record analysis.
- Burst detection depends on the configured window and threshold.
- Detected patterns do not independently prove root causes.
- API latency statistics describe only the supplied log data.
- Further investigation is required to confirm underlying causes.
