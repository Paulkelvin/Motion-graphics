# QA: dance3_final.mp4

1080x1920 @ 30.000 fps, 55.00 s, audio: True

| level | check | detail |
|---|---|---|
| PASS | frame 0 | mean 32.2, contrast 32.4; still confirm it's a finished composition |
| PASS | single-frame flashes | none |
| WARN | pops | small spikes at [29.433]: intended hits, or glitches/stray transitions? |
| INFO | detected cuts | [13.833, 20.2, 20.233, 20.267, 20.533, 20.567, 28.567, 28.6, 28.633, 28.667, 28.7, 30.7, 30.733, 30.767, 30.8, 30.833, 30.867, 30.9, 30.933, 30.967, 32.5, 38.367, 50.433] |
| WARN | flat frames | near-uniform frames at [{'from': 51.33, 'to': 51.37}, {'from': 54.73, 'to': 55.0}]: blank transition frames? |
| PASS | loudness | -14.5 LUFS (target -14.0 +/-1), true peak -1.2 dBTP (<= -1.0) |
| INFO | loudest moment | loudest 100 ms at 14.35 s (-7.5 dBFS); is this the payoff? |
| WARN | silence before peak | silences >= 0.4 s below -30.0 dBFS: [{'from': 7.05, 'to': 7.55}, {'from': 54.25, 'to': 55.0}] |

Sheets: qa/beats_sheet.jpg, qa/phone_sheet.jpg, qa/hook_sheet.jpg
Look at all three: numbers catch broken, not bad. The hook sheet is the muted test.
