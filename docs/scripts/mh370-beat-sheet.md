> **Superseded** by `docs/projects/mh370/` (60-second version with creative bible and image prompts). Kept for reference.

# Beat sheet: Flight MH370 (vertical explainer in the ref1 style)

Planned length **76 s (2271 frames at 30 fps)**, **174 words** of narration, **21 beats**, 9:16 (720x1280 or 1080x1920).
Planned pace 0.36 s per word (the reference's median word-to-word) plus small breaths and the pauses in the table; the reference ran 2.26 words/s including pauses (136 wpm). **All times and cut frames are PLANNED**; after the voice-over is recorded, re-time every cut to the real word starts with `python -m va audio <id>` (cuts land within +/-150 ms of the word that names the new thing).

## 1. Story in five lines
1. **Hook:** a plane with 239 people vanished, and more than twelve years later it is still missing.
2. **Act 1, the last normal night:** the flight leaves, the transponder goes silent, civilian radar loses it, military radar keeps seeing something off route. Then nothing.
3. **Act 2, the only clue:** automatic satellite contact for hours points to an arc in the southern Indian Ocean.
4. **Act 3, the search:** about 120,000 km2 of seabed searched over nearly three years, then a private 'no find, no fee' search. Both find nothing.
5. **Act 4 and 5, proof and no answer:** a wing part washes up on Réunion and is confirmed; investigators cannot determine what happened; new searches in 2025 and 2026 find nothing; the families are still waiting.

**Tone rules.** Facts only, no theories presented as findings (no 'hijack', 'pilot', 'shot down' claims), no re-creation of the crash, no faces or names of passengers or crew, no invented dialogue or last radio words (not confirmed in our sources). Say 'investigators could not determine', not 'we know'. Disclose AI-generated imagery in the description.

## 2. Beat table
| Beat | Time (s) / frames | Narration (cut word in bold) | Visual | Transition | Caption | Sound | Fact |
|---|---|---|---|---|---|---|---|
| B1 (Hook) | 0.0-3.1 s<br>f0-92<br>cut f11 | A **plane** carrying two hundred thirty-nine people vanished. | Night sky, no horizon. A white AIRLINER silhouette (original vector) rises from the bottom edge and fills with the night-sky picture. | SIL | Kinetic '239' large on 'two hundred'; rest word-by-word | Low boom on 'plane' (first hit of the film), then 0.5 s near-silence after 'vanished' | F1 |
| B2 (Hook) | 3.6-6.4 s<br>f107-191<br>cut f107 | **Twelve** years on, it is still missing. | Date card counts '2014' up to '2026', then settles on 'STILL MISSING' in heavy condensed type. | PUSH | Word-by-word; 'STILL MISSING' as kinetic text | Music bed enters at -10 dB under the voice | F2 |
| B3 (Act 1) | 6.7-11.4 s<br>f200-343<br>cut f211 | On **March** eighth, twenty fourteen, Malaysia Airlines Flight 370 left for Beijing. | Date card '8 March 2014' over an airport apron at night (shallow depth of field, strong vignette, grain), then the route Kuala Lumpur to Beijing is drawn on in one stroke while an ID-style card slides in: 'BOEING 777 / ABOARD: 239' with a red connector line to the route. | DRAW | Word-by-word; labels KUALA LUMPUR / BEIJING in mono | Soft tick on each city label | F3 |
| B4 (Act 1) | 11.7-14.5 s<br>f350-435<br>cut f408 | Soon after takeoff, the transponder **went** silent. | Radar scope: the aircraft's blip with its label; the label disappears. | RED | Word-by-word; 'silent' held 6 f longer | Low boom on 'silent'; music ducks to near zero for 0.4 s | F4 |
| B5 (Act 1) | 14.7-16.4 s<br>f442-491<br>cut f442 | **Civilian** radar lost it. | Same scope, now empty, in black and white after the red hit. | CUT | Word-by-word | - | F4 |
| B6 (Act 1) | 16.4-19.9 s<br>f491-597<br>cut f491 | **Military** radar kept tracking something, far off its route. | Map: a dashed red line leaves the planned route (the planned route stays as a faint line). | IRIS | Word-by-word | Rising tone, no hit | F5 |
| B7 (Act 1) | 20.2-21.3 s<br>f607-638<br>cut f622 | Then, **nothing.** | Black. A single dot on the map pulses once and is gone. | BLACK | Kinetic 'NOTHING.' small, centred, 1.2 s | Total silence (music out): the quiet beat before the clue | F5 |
| B8 (Act 2) | 21.9-25.7 s<br>f658-771<br>cut f679 | But a **satellite** kept making automatic contact with the plane. | Dive into the dot (it becomes a satellite icon); thin rings pulse from it. | DIVE | Word-by-word; 'satellite' kinetic | Music returns with a low pulse | F6 |
| B9 (Act 2) | 26.0-30.5 s<br>f780-915<br>cut f780 | **Those** faint signals pointed to an arc across the southern Indian Ocean. | Rings tighten into a bright curved line, the arc is drawn on the map; a statement card slides up ('24 March 2014: Malaysia says the flight ended in the southern Indian Ocean') and a red circle is hand-drawn around 'southern Indian Ocean'. | DOC | Word-by-word; red circle draw-on timed to 'Ocean' | One low riser into the next act | F7 |
| B10 (Act 3) | 30.9-35.0 s<br>f927-1051<br>cut f927 | **Searchers** scanned about one hundred twenty thousand square kilometres of seabed. | Sonar grid fills square by square over the arc; counter reads 120,000 km2. | PUSH | Word-by-word; counter as kinetic type | - | F8 |
| B11 (Act 3) | 35.3-38.9 s<br>f1059-1167<br>cut f1059 | **Nearly** three years. Around two hundred million Australian dollars. | Date cards '2014' to '2017' on the left, cost counter on the right. | CUT | Word-by-word | Quiet ticks while the counter runs | F8 |
| B12 (Act 3) | 39.3-40.6 s<br>f1180-1218<br>cut f1180 | **They** found nothing. | Empty seabed texture, grid fully filled. Hold. | BLACK | Kinetic 'NOTHING.' large (the echo of the first one) | Low boom on 'nothing', then 0.7 s silence | F8 |
| B13 (Act 3) | 41.3-45.3 s<br>f1239-1360<br>cut f1239 | **A** private company tried again, on a no-find, no-fee deal. | Ship icon sweeps the neighbouring area; contract card slides in: 'NO FIND, NO FEE'. | CARD | Word-by-word | - | F9 |
| B14 (Act 3) | 45.6-46.2 s<br>f1369-1385<br>cut f1369 | **Nothing.** | Same empty seabed, a second grid laid next to the first. | CUT | Kinetic 'AGAIN.' | Short low boom | F9 |
| B15 (Act 4) | 46.7-49.8 s<br>f1401-1493<br>cut f1401 | **The** only proof came from the sea itself. | Shoreline at dawn, warm amber (the first warm colour in the film). | IRIS | Word-by-word | Music turns warmer | F10 |
| B16 (Act 4) | 50.1-56.2 s<br>f1502-1687<br>cut f1513 | In **July** twenty fifteen, a wing part washed up on Réunion Island, thousands of kilometres away. | Close-up of a worn aircraft wing section on sand (original or licensed image; no real wreckage photo without rights); a line is drawn on the map from the search area to Réunion with a distance label. | BLOOM | Word-by-word; 'RÉUNION' label | Single soft swell | F11 |
| B17 (Act 4) | 56.5-59.6 s<br>f1696-1788<br>cut f1696 | **It** was confirmed as part of Flight 370. | Confirmation card ('Confirmed: Boeing 777 flaperon, September 2015') pushes up; red circle on 'Confirmed'. | DOC | Word-by-word | - | F10 |
| B18 (Act 5) | 60.2-64.4 s<br>f1805-1933<br>cut f1816 | In **twenty** eighteen, investigators said they could not determine what happened. | Report cover (original design, not an official logo) peels away to a blank page. | PEEL | Word-by-word | - | F12 |
| B19 (Act 5) | 64.7-68.9 s<br>f1942-2066<br>cut f1942 | **New** searches in twenty twenty-five and twenty twenty-six found nothing too. | Two new small grids on the map, date cards '2025' and '2026'. | CUT | Word-by-word | - | F13 |
| B20 (Act 5) | 69.3-73.2 s<br>f2078-2195<br>cut f2078 | **Twelve** years on, the families are still waiting for answers. | Slow push-in on an empty airport gate seat at night. No people, no faces. | PUSH | Word-by-word, slower reveal (1 word per 0.5 s) | Music resolves; one very quiet low note, no boom | F13 |
| B21 (End) | 73.9-75.7 s<br>f2217-2271<br>cut f2217 | **Your** call to action here | End card: original sign-off with typed title and a call-to-action pill that fills like a loading bar and types the URL. | CUT | Typed in on the card | Music out; soft click as the pill fills | - |

## 3. Transition recipes used (measured on the reference)
- **SIL** (x1): Silhouette matte (shape = the subject): rises from the bottom over ~14 f, fast start (10/50/90 % at +1 / +4 / +10 f), solid white, then fades into the picture over ~6 f. 20 fps cadence.
- **PUSH** (x3): Vertical cover push: new scene rises over the old one in ~14 f, strong ease-out (10/50/90 % at +0 / +4.5 / +10.5 f); old scene drifts up only ~15 % as fast.
- **DOC** (x2): Document cover push + slow zoom: seam 0.95 -> 0.05 in 17 f, very fast start (10/50/90 % at +1.5 / +4.5 / +11 f), then the page keeps scrolling/zooming.
- **IRIS** (x2): Top-down circular reveal, STEPPED: area 0.14 -> 0.37 -> 0.61 -> 0.69 in three 3-frame holds (~10 f). The disc centre sits above the frame.
- **RED** (x1): Red hit: tint jumps in ONE frame, decays over 7 f while saturation falls to black-and-white and blur releases over 9 f (20 fps).
- **DIVE** (x1): Scale-through match cut with red hit: dive into a small bright detail (it stays centred), red + blur peak on the swap frame, tint decays 6 f, blur releases 8 f.
- **CARD** (x1): Card slide-in from the right edge in ~16 f, decelerating (10/50/90 % at +0.6 / +4.3 / +12 f); connector lines already attached.
- **DRAW** (x1): Hand-drawn stroke: slow lead-in then fast: 10/50/90 % at +7.7 / +10.9 / +14.7 f of a ~20 f window (S-curve, 30 fps).
- **BLOOM** (x1): Bloom reveal: a soft glow blob grows, brightness peaks (+60 %) on the frame the object resolves inside it (~12 f).
- **PEEL** (x1): Page peel/curl over ~10 f revealing the next screen.
- **CUT** (x5): Hard cut on the word start (+/-150 ms).
- **BLACK** (x2): Cut to black, hold, sound drops out.

Transition mix: SIL 1, PUSH 3, DOC 2, IRIS 2, RED 1, DIVE 1, CARD 1, DRAW 1, BLOOM 1, PEEL 1, CUT 5, BLACK 2. Hard cuts are 33 % of beats (reference: about one in four).

## 4. Meaning map (why each transition is where it is)
- **Silhouette matte = the unknown takes shape** (B1). The aircraft shape rises as a white mask, then becomes the night sky: we start with the shape of the thing we cannot find.
- **Red hit = something just broke** (B4). Used once, on 'silent'.
- **Iris from the top = a new place or a new angle** (B6 to the map, B15 to the shore).
- **Dive (scale-through) = the tiny signal becomes the big clue** (B8).
- **Document push + red circle = evidence** (B9, B17).
- **Black and silence = the weight beats** (B7, B12, B14). Nothing else in the film is allowed to be quiet, so these land.
- **Colour script:** cool navy for night and radar, red only for loss, desaturated teal-grey for the search, **first warm amber at B15** when real proof appears, then back to cool for the unanswered ending.

## 5. Style settings to apply (all measured on the reference)
- **Captions:** one word at a time, monospace, white on a small dark rounded box, centred at **y 71 %**, text height about **3.2 %** of frame height; words swap on word starts.
- **Kinetic type** for four moments only: '239', 'STILL MISSING', 'NOTHING.', 'AGAIN.'. Heavy condensed face, slight distress texture, built word by word.
- **Cadence:** the first seven beats (B1-B7) at **20 fps** (every frame with f mod 3 = 1 repeats the previous: `f - (f % 3 === 1 ? 1 : 0)`), the rest at **30 fps**, as in the reference's first third (the first 22 s here).
- **Pacing:** each beat is built from 2-3 shots or overlay changes so the average shot stays near 1.7 s (the reference's mean); the longest holds (about 2 s) on the evidence beats, bursts of 0.3-0.8 s on the radar and map beats.
- **Finish:** halftone dots + film grain (sigma about 5), strong vignette (corners about 0.5 of centre), soft bloom on lights; neon-red only on loss labels.
- **Audio:** voice about -17.7 LUFS integrated, music ducked at least 10 dB under the voice, boom hits only on B1, B4, B12 (and a short one on B14); true peak kept under -1 dBTP (the reference peaked at -0.1).

## 6. Facts and sources to verify before recording
Facts below were checked against web sources on the day this was written; sources disagree in places, which is why the film states **no exact minutes** for the radar events.

| Ref | Claim used | Source |
|---|---|---|
| F1 | 239 people on board; Boeing 777; Kuala Lumpur to Beijing | https://www.cbsnews.com/news/mh370-missing-plane-search-resumes-indian-ocean-infinity-12-years-later |
| F2 | Still missing after 12+ years (latest searches ended without finding the aircraft, early 2026) | https://www.npr.org/2026/03/09/g-s1-112960/12-years-missing-flight-mh370 |
| F3 | Disappeared from air traffic control radar on 8 March 2014 | https://infrastructure.gov.au/infrastructure-transport-vehicles/vehicles/aviation/joint-agency-coordination-centre/timeline |
| F4 | Transponder/Mode S symbol lost, and civilian radar lost it, about 01:20-01:21; sources give slightly different minutes, so the film states no minute | https://wikipedia.com/wiki/MH370 |
| F5 | Military radar kept tracking the aircraft after civilian radar lost it; track length differs between sources, so the film states no duration | https://www.rte.ie/news/newslens/2018/0529/966788-key-moments-in-hunt-for-mh370 |
| F6 | Satellite 'handshake' exchanges with the aircraft were the only information available; basis for the southern route | https://flightsafety.org/asw-article/manual-inputs/ |
| F7 | Malaysia's PM said on 24 March 2014 the flight ended in the southern Indian Ocean (verify date against the Australian timeline) | https://www.mprnews.org/story/2014/03/24/newsflight-370 |
| F8 | Underwater search May 2014-January 2017, about 120,000 km2, about A$200 million (sources give A$150-200M / US$160M; the film says 'roughly two hundred million Australian dollars', so CHECK the ATSB figure before final) | https://www.atsb.gov.au/mh370/ |
| F9 | Ocean Infinity, January-May 2018, 'no find, no fee' (US$70M only on success) | https://www.aljazeera.com/amp/news/2018/5/29/years-long-search-for-missing-malaysian-airliner-ends |
| F10 | Flaperon found on Réunion late July 2015; confirmed by Malaysia in early August and by French authorities on 4 September 2015 | https://www.npr.org/sections/thetwo-way/2015/09/04/437539081/french-investigators-confirm-wing-fragment-came-from-flight-mh370 |
| F11 | Réunion is roughly 4,000 km from the search area | https://www.irishtimes.com/news/world/asia-pacific/search-area-for-mh370-will-be-unchanged-by-confirmation-of-debris-1.2309268 |
| F12 | 2018 safety investigation report: unable to determine the cause (released 30/31 July 2018, sources differ) | https://www.dailysabah.com/asia/2018/07/30/final-report-on-mh370-flight-offers-no-new-clues-unable-to-determine-the-cause-of-disappearance/amp |
| F13 | Ocean Infinity searches 25-28 March 2025 and 31 Dec 2025-23 Jan 2026 (about 7,571 km2): no wreckage; families (Voice370) urge the search to continue | https://www.pbs.org/newshour/world/renewed-search-for-missing-flight-mh370-comes-up-empty-12-years-later-as-families-press-for-answers |

**Deliberately not used (could not be confirmed):** the passenger/crew split, the last radio words, exact handshake times, the exact radar minutes, any cause or theory. If you want any of these, check the Malaysian safety investigation report and the ATSB documents first.

**Re-check right before publishing:** whether any new search has started or ended since March 2026 (our latest source is dated March 2026) and the exact A$ cost of the search (F8).

## 7. Assets to prepare (all original or licensed)
- Vector graphics (draw ourselves): airliner silhouette, world/regional map with routes, radar scope, satellite icon, signal rings, sonar grid, ship, report cover, ID-style cards, end card.
- Images (AI-generated or licensed, consistent lighting per act): night airport apron, empty gate seat, empty seabed texture, shoreline at dawn, worn wing section on sand. No real wreckage photos or victim images without rights.
- Fonts: a monospace for captions; a heavy condensed for kinetic type; a light geometric sans for date cards.
- Audio: calm, low drone bed; 3-4 low hits; soft ticks; our own voice-over (record first, then re-time).

## 8. Build order
1. Lock the script and the fact table; record the voice-over. 2. Run `va audio` for word timestamps and re-time `docs/scripts/mh370-beats.json`. 3. Build the 12 reusable transitions from the kit (`remotion-app/src/Kit.tsx`, replay measured curves) with our own graphics. 4. Assemble beats with cuts on word starts and the 20/30 fps cadence. 5. Add captions, kinetic type, grain/halftone/vignette. 6. Mix. 7. Render, then compare cut frames and curves against this sheet.