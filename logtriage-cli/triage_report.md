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




## Incidents found 
All three incidents happened on 3 November. No bursts were found on 4 November. A burst means at least 20 warnings or errors from one component within 5 minutes.

### 1. scanner.DOCK-3 (09:30-11:00)

scanner.DOCK-3 had trouble reading labels for 90 minutes. It tried to read the barcodes, but many times it could not. The tool counted 695 warnings and errors in this time, and the main code was NO_READ.

### 2. sorter.CV-04 (14:00-14:20)

The component sorter.CV-04 reported repeated jams for 20 minutes. The tool counted 123 warnings and errors during this period, and 121 of them were JAM_DETECTED errors. This was the shortest incident, but the errors occurred very close together.

### 3. wms-api.http (16:30-17:15)

wms-api.http started to fail after version 2.14.0 was deployed at 16:30. The tool counted 308 warnings and errors in 45 minutes, and 290 of them were HTTP_500 errors.The error details show KeyError 'consignee_postcode', which means that the postcode field was missing from the data. The timing suggests that the new version caused the problem.



## Recommended actions
1. scanner.DOCK-3 
- Clean and test the scanner at Dock 3.
- Replace the scanner if the read failures continue.
- Check the print quality of the labels at this dock.

2. sorter.CV-04
- Inspect the machine to find the cause of the jams.
- Complete this inspection before the next busy period. 

3. wms-api.http
- Return back version 2.14.0, or fix the code so that it can handle a missing postcode.
- Check the labels created between 16:30 and 17:15, because some may be missing or incorrect.
- Add a test for data without a postcode before the next deployment.



## Limits of this triage

1. A burst can be missed if it is split between two time windows. - Events are counted in fixed 5-minute windows, so fewer than 20 events may be found in each window.
   
2. Small or slow problems cannot be detected as bursts. -  A burst is reported only when 20 or more warnings or errors are found in one window.
  
3. Lines that do not follow the normal log format cannot be read. - The same format is expected for every line. 563 lines were counted as malformed, and many of them are error details (stack traces).
  
4. Real cause of a problem cannot be confirmed. - Only log files were used. Time of a problem is shown in the logs, but the cause is not always shown.
  
