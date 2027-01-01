# Log triage report

Files read:

- .\logs\scanner_2026-11-03.log
- .\logs\scanner_2026-11-04.log
- .\logs\sorter_2026-11-03.log
- .\logs\sorter_2026-11-04.log
- .\logs\wms-api_2026-11-03.log
- .\logs\wms-api_2026-11-04.log

- lines: 77110
- records: 76547
- malformed: 563

## Top errors

| component | code | count |
|---|---|---|
| wms-api.http | HTTP_500 | 387 |
| sorter.CV-04 | JAM_DETECTED | 133 |
| scanner.DOCK-3 | DEVICE_OFFLINE | 16 |
| scanner.DOCK-2 | DEVICE_OFFLINE | 13 |
| sorter.CV-05 | JAM_DETECTED | 10 |

## Bursts

| component | start | end | count |
|---|---|---|---|
| scanner.DOCK-3 | 2026-11-03 09:30 | 11:00 | 695 |
| wms-api.http | 2026-11-03 16:30 | 17:15 | 308 |
| sorter.CV-04 | 2026-11-03 14:00 | 14:20 | 123 |

## API latency (ms)

| n | min | mean | p95 | max |
|---|---|---|---|---|
| 32727 | 20.0 | 208.8 | 294.0 | 2999.0 |
