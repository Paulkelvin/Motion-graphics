# QA: dance4_final.mp4

1080x1920 @ 30.000 fps, 56.67 s, audio: True

| level | check | detail |
|---|---|---|
| PASS | frame 0 | mean 32.2, contrast 32.4; still confirm it's a finished composition |
| PASS | single-frame flashes | none |
| PASS | pops | none |
| INFO | detected cuts | [13.967, 19.467, 26.633, 26.667, 34.567, 34.6, 34.633, 34.667, 34.7, 34.733, 34.767, 34.8, 34.833, 34.867, 34.9, 34.933, 36.4, 45.1, 52.633] |
| WARN | frozen stretch | 52.63-54.03 s (1.4 s): designed hold or dead air? |
| WARN | flat frames | near-uniform frames at [{'from': 26.7, 'to': 26.97}, {'from': 54.03, 'to': 54.07}, {'from': 56.4, 'to': 56.67}]: blank transition frames? |
| PASS | loudness | -14.5 LUFS (target -14.0 +/-1), true peak -1.5 dBTP (<= -1.0) |
| INFO | loudest moment | loudest 100 ms at 46.55 s (-7.6 dBFS); is this the payoff? |
| WARN | silence before peak | silences >= 0.4 s below -30.0 dBFS: [{'from': 7.05, 'to': 7.55}, {'from': 13.75, 'to': 14.15}, {'from': 55.4, 'to': 56.65}] |

Sheets: qa/beats_sheet.jpg, qa/phone_sheet.jpg, qa/hook_sheet.jpg
Look at all three: numbers catch broken, not bad. The hook sheet is the muted test.
