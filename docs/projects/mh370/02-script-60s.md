# MH370: 60-second script (beat cards)

Planned **62 s (1849 f at 30 fps)**, **130 spoken words**, **15 beats**, 9:16. All timings are PLANNED and will be re-timed to the real voice-over (word timestamps).

Each card says what we see, which transition carries it, **why that transition**, how it moves, the texture, the caption, the sound, which images it needs, and which verified fact it rests on (table at the end).

## N1 | 0.0-4.7 s | f0-142 | cut on 'It' (f103) | 20fps
**Narration:** Two hundred thirty-nine people boarded a flight to Beijing. **It** never landed.  
*Delivery:* Calm, factual, a touch of weight on 'never'. Slightly slower on the last three words.

- **Visual:** A split-flap departure board in a dark terminal: the BEIJING row flips into place, the passenger counter flips 000 -> 239 digit by digit. Cut to the gate window: an unmarked widebody parked in apron light, rain beading on the glass.
- **Transition:** SPLIT-FLAP FLIP into WINDOW PUSH-IN
- **Why:** A departure board is the most 'ordinary travel' object there is, so the story starts in normal life. The flaps stopping on 239 makes the number physical. It also becomes the bookend: the board returns, empty, in the last beat.
- **Motion:** Flaps flip with 3D rotateX and a hard stop-click (6-8 frames per digit, staggered 3 f); then a slow 6 % push-in on the window with 2.5D parallax (glass reflections, seat backs, plane at three depths).
- **Texture / FX:** 35mm night grain (sigma ~5), cool teal-navy, sodium-amber highlights, strong vignette, subtle halation on the apron lights. 20 fps cadence.
- **Caption:** Kinetic '239' (the flaps ARE the type); then word-by-word caption at y 71 %, 3.2 % text height, mono.
- **Sound:** Low sub-hit on 'never', then 0.45 s near-silence. Room tone and a distant jet spool underneath.
- **Images needed:** S0, N1-01, N1-02, N1-03
- **Fact:** F1

## N2 | 5.2-10.3 s | f155-309 | cut on 'transponder' (f270) | 20fps
**Narration:** In the early hours of March eighth, twenty fourteen, its **transponder** went silent.  
*Delivery:* Level, observational. 'silent' lands a half-beat early and is not stressed.

- **Visual:** Radar scope, phosphor green on near-black. One blip with a label (MH370) travels along a faint route. On 'silent' the label tears apart with a signal-loss glitch (horizontal slices, RGB split) and the blip stops updating: only a fading afterglow remains.
- **Transition:** SIGNAL-LOSS GLITCH (+ red hit)
- **Why:** Glitch is reserved for the moment information is lost, so the audience learns the grammar: glitch = data lost. It is also literally what a transponder dropout looks like on a screen. One red frame marks the break (measured on the reference: tint jumps in one frame, decays over ~7 f, desaturates to B&W).
- **Motion:** Radar sweep rotates (one revolution per 2 s). Label tracks the blip, then jitters 3 f, slices shift +/-12 px for 4 f, RGB split 6 px, one red frame, then the picture drains to monochrome over 7 f.
- **Texture / FX:** CRT scanlines (2 px), phosphor bloom, slight barrel curvature, grain; the glitch adds block noise. 20 fps cadence.
- **Caption:** Word-by-word; 'silent' held 6 frames longer.
- **Sound:** Soft radar ping every 2 s; on 'silent' the ping stops mid-cycle, a low boom hits and the music ducks to ~0 for 0.4 s.
- **Images needed:** N2-01, N2-02, N2-03
- **Fact:** F4

## N3 | 10.6-15.8 s | f318-474 | cut on 'radar' (f378) | 20fps
**Narration:** Civilian **radar** lost it. Military radar kept tracking something, far off its route.  
*Delivery:* Slightly quicker; the second sentence builds, ends on 'route' with a small lift.

- **Visual:** Split into two radar views. Left (civilian): empty. Right (military): a single amber return, drifting well off the planned route (a dashed grey line); a red dotted track draws itself after it. Paper chart and plotting pins as insert shots.
- **Transition:** RADAR-SWEEP WIPE
- **Why:** The rotating beam physically 'reveals' the next picture: we are literally looking through the radar. It also lets the same shape (the sweep) connect two shots without a cut.
- **Motion:** A conic-gradient beam sweeps 360 degrees in 14 frames, leaving a phosphor trail that is the reveal mask. The red track is a stroke draw-on (slow lead-in, fast middle, S-curve, ~20 f).
- **Texture / FX:** Amber phosphor for military view vs green for civilian, so colour carries 'who sees what'. Dust specks, paper grain on the chart insert.
- **Caption:** Word-by-word; two small labels CIVILIAN / MILITARY in mono.
- **Sound:** Two different ping pitches (civilian high, military low). Quiet paper rustle on the chart insert.
- **Images needed:** N3-01, N3-02, N3-03, N3-04
- **Fact:** F5

## N4 | 16.1-17.2 s | f484-515 | cut on 'nothing' (f499) | 20fps
**Narration:** Then, **nothing.**  
*Delivery:* Dropped in pitch and speed. A full breath before 'nothing'.

- **Visual:** Black. One ping ring expands from the centre, thins, and is gone.
- **Transition:** BLACK + PING RING
- **Why:** The first of three 'weight' beats. The ring is the film's motif: a signal going out. Here it finds nothing.
- **Motion:** Ring radius eases out over 24 f while its stroke thins to 0; the final frame is pure black for 8 f.
- **Texture / FX:** None; clean black on purpose (no grain, so the silence reads as emptiness).
- **Caption:** Small kinetic 'NOTHING.' fades in under the ring, 1.2 s.
- **Sound:** Everything drops out. Only one sine ping and its decay. This is the quietest second of the film.
- **Images needed:** (built in code)
- **Fact:** F5

## N5 | 18.0-22.1 s | f539-663 | cut on 'a' (f578) | 30fps
**Narration:** One thread remained: **a** satellite, in automatic contact for hours.  
*Delivery:* Brighter, a little hopeful; 'hours' stretched.

- **Visual:** The black ring becomes a distant dot over the planet: we dive into the dot and it resolves into a satellite hanging above the curved night Earth; thin handshake rings pulse down toward a lone point on the surface.
- **Transition:** SCALE-THROUGH DIVE (match cut: dot -> satellite)
- **Why:** A shape match: the dot at the end of N4 is the same dot we dive into, so the clue literally grows out of the nothing. Colour turns from red/green to cold blue, the first calm colour in the film.
- **Motion:** Zoom 1 -> 14x over 22 f with a small red-to-blue hit on the swap frame (blur peak on the swap, releases over 8 f), then a slow orbital drift (0.5 deg per second) with parallax stars.
- **Texture / FX:** Cold blue, star grain, lens dirt, light bloom on the satellite's panels.
- **Caption:** Word-by-word; 'satellite' kinetic.
- **Sound:** Music returns with a low pulse; each handshake ring has a soft sonar tick.
- **Images needed:** N5-01, N5-02
- **Fact:** F6

## N6 | 22.4-26.2 s | f672-786 | cut on 'across' (f726) | 30fps
**Narration:** It pointed to an arc **across** the southern Indian Ocean.  
*Delivery:* Clear, almost a reveal; 'arc' gets a slight rise.

- **Visual:** Orthographic globe, camera orbiting down the Earth toward the southern Indian Ocean. A bright arc draws itself across the water; a red circle is hand-drawn around the words 'SOUTHERN INDIAN OCEAN' on a statement card that slides up.
- **Transition:** GLOBE ORBIT + DOCUMENT PUSH + RED CIRCLE DRAW-ON
- **Why:** The orbit gives scale (it is a huge place); the document push and hand-drawn circle are the 'evidence' grammar we reuse for every official fact.
- **Motion:** Camera orbit 60 degrees over 54 f, ease-out; arc stroke draws in 24 f; card slides in 16 f; circle drawn in ~7 f after a slow lead-in.
- **Texture / FX:** Matte globe, night-side city-light specks, film grain, paper texture on the card.
- **Caption:** Word-by-word; card text in mono, circle in red.
- **Sound:** A slow rising riser; soft 'pen on paper' sound as the circle is drawn.
- **Images needed:** N6-01, N6-02
- **Fact:** F7

## N7 | 26.6-32.5 s | f796-976 | cut on 'Searchers' (f796) | 30fps
**Narration:** **Searchers** swept a hundred and twenty thousand square kilometres of seabed. Nearly three years. Nothing.  
*Delivery:* Measured, a steady drumbeat; the final 'Nothing.' is flat and short.

- **Visual:** Underwater descent through dark water into a bathymetric landscape drawn as glowing contour lines; a sonar grid fills square by square with a rolling sweep; counters run: 120,000 km2 and 2014 -> 2017.
- **Transition:** CONTOUR-LINE MORPH + SONAR GRID FILL
- **Why:** The seabed is the story's setting, and contour lines are how people actually map it. A grid filling square by square feels like effort and time passing, and a counter sells the scale. The film ends this beat on an empty grid.
- **Motion:** Contours grow outward from the camera with a staggered 2 f delay per ring; the sonar sweep moves across the grid; the counter eases out over 60 f; descent is a slow dolly with floating particles.
- **Texture / FX:** Deep blue-black water, marine snow particles, caustic light from above fading with depth, grain.
- **Caption:** Counters as kinetic type (mono + heavy condensed); caption word-by-word.
- **Sound:** Low pressure drone, sonar ping per row of the grid; 'Nothing.' gets a low boom and 0.7 s silence.
- **Images needed:** N7-01, N7-02, N7-03
- **Fact:** F8

## N8 | 33.0-37.2 s | f990-1117 | cut on 'A' (f990) | 30fps
**Narration:** **A** private company tried too, no find, no fee. Nothing.  
*Delivery:* Slight dryness on 'no find, no fee'. 'Nothing.' is the same flat delivery as before, so it echoes.

- **Visual:** A survey ship at night; a small underwater vehicle drops away on its tether. A second grid lays itself beside the first. A contract card slides in: 'NO FIND, NO FEE'.
- **Transition:** CARD SLIDE-IN + SECOND GRID
- **Why:** Repeating the grid shows the repeat effort; the identical empty result is the point. The card is the same slide-in grammar used for every 'document' so the viewer reads it instantly.
- **Motion:** Card slides in over 16 f; second grid fills in 40 f beside the first; the camera pulls back to show both empty.
- **Texture / FX:** Same deep blue as N7 so the two searches read as one world; ship lights bloom.
- **Caption:** Word-by-word; 'NOTHING.' echo.
- **Sound:** Short low boom on the second 'Nothing', the lightest of the three.
- **Images needed:** N8-01, N8-02
- **Fact:** F9

## N9 | 37.8-40.2 s | f1135-1206 | cut on 'Then' (f1135) | 30fps
**Narration:** **Then** the sea gave something back.  
*Delivery:* A breath of warmth. Slower, a slight smile in the voice, not sentimental.

- **Visual:** A single ping ring starts on the dark water and, as it grows, it becomes ripples around a floating piece of debris at dawn; warm light breaks across the surface.
- **Transition:** RIPPLE MATCH CUT (ping ring -> water ripple) + LIGHT LEAK FLASH
- **Why:** The film's motif (the ping ring) turns into a real ripple, so the signal that found nothing finally finds something. The first warm light in the film announces proof.
- **Motion:** Ring-to-ripple: same circle, crossfade over 8 f while the colour shifts cool -> amber; a 6 f light leak flares from the right edge; camera floats down to the water.
- **Texture / FX:** First warm palette: amber and pale gold, soft halation, less vignette.
- **Caption:** Word-by-word.
- **Sound:** Music turns warmer; a single soft swell; a gentle water sound under the ripples.
- **Images needed:** N9-01, N9-02
- **Fact:** F10

## N10 | 40.5-45.1 s | f1215-1354 | cut on 'July' (f1226) | 30fps
**Narration:** In **July** twenty fifteen, a wing part washed up on Réunion Island.  
*Delivery:* Clear and exact; this is the factual anchor of the film.

- **Visual:** A shoreline: a weathered aircraft part half-buried in sand, barnacles on the surface; macro of its edge. The camera pulls out to a map with a line drawn from the search area to Réunion and a distance label.
- **Transition:** BLOOM REVEAL + MAP DRAW-ON
- **Why:** Bloom lets the object appear out of light (it 'surfaces'). The line on the map then answers 'how far did it travel?' without a word.
- **Motion:** Glow blob grows over 12 f while the object resolves inside it (brightness peak +60 % on the swap frame); map line draws in 20 f with the S-curve; label counts up.
- **Texture / FX:** Warm sand, salt haze, soft grain; slightly lifted blacks (the film's lightest scene).
- **Caption:** Word-by-word; 'RÉUNION' label in mono.
- **Sound:** Waves, wind, gulls far away; a slow tonal note.
- **Images needed:** N10-01, N10-02, N10-03
- **Fact:** F11

## N11 | 45.4-46.9 s | f1363-1408 | cut on 'Confirmed' (f1363) | 30fps
**Narration:** **Confirmed:** Flight 370.  
*Delivery:* Flat, firm; no drama.

- **Visual:** A confirmation card pushes up over the beach; a red circle is hand-drawn around 'CONFIRMED'; a paper stamp lands.
- **Transition:** DOCUMENT PUSH + STAMP
- **Why:** Same evidence grammar as N6 (document + red circle) but with the stamp as the full stop: proof, finally. Repetition teaches the viewer what 'official' looks like.
- **Motion:** Seam rises 0.95 -> 0.05 in 17 f (very fast start, long tail); stamp scales 1.4 -> 1.0 in 4 f with a 2 f screen shake.
- **Texture / FX:** Paper grain, ink bleed on the stamp, slight rotation 3 degrees.
- **Caption:** Typed text on the card; stamp in red.
- **Sound:** Paper slap + stamp thud (a real, short, dry sound).
- **Images needed:** N11-01
- **Fact:** F10

## N12 | 47.4-49.7 s | f1421-1492 | cut on 'Investigators' (f1421) | 30fps
**Narration:** **Investigators** could not determine what happened.  
*Delivery:* Quiet and level. No emotion tag beyond a measured, grave tone.

- **Visual:** A report cover lifts and peels away like a page, revealing an empty page; the only text left types out and one line is struck through.
- **Transition:** PAGE PEEL
- **Why:** A peel shows something being removed from view: the answer is not on the page. It is the only 3D-feeling move in the film, so it stands out.
- **Motion:** Peel curl advances over 10 f; the revealed page is blank; typed line fades out letter by letter.
- **Texture / FX:** Desaturated, B&W tone returning, strong vignette.
- **Caption:** Word-by-word; the typed line is the caption for this beat.
- **Sound:** Paper sound, a long low note; the room goes still.
- **Images needed:** N12-01, N12-02
- **Fact:** F12

## N13 | 50.3-54.1 s | f1508-1622 | cut on 'New' (f1508) | 30fps
**Narration:** **New** searches in twenty twenty-five and twenty twenty-six found nothing.  
*Delivery:* Even; the last two words land slowly.

- **Visual:** The map returns: two small new grids appear, a ping ring from each grows, fades, and finds nothing. Date cards 2025 / 2026 slide in.
- **Transition:** PING RINGS (stepped) + DATE CARDS
- **Why:** The motif returns for the last time: the rings are smaller and fainter than in N4 (hope is thinner). Stepped, 3-frame-hold ring growth is taken from the reference's iris, it makes the rings feel mechanical, like a search that keeps running.
- **Motion:** Rings grow in 3-frame holds (area 0.14 -> 0.37 -> 0.61 -> 0.69), 2 rings offset by 9 f; date cards slide in over 16 f.
- **Texture / FX:** Cold navy again, less grain, thin lines.
- **Caption:** Word-by-word.
- **Sound:** Two tiny pings, each fainter than the last.
- **Images needed:** N13-01
- **Fact:** F13

## N14 | 54.5-57.7 s | f1636-1732 | cut on 'Twelve' (f1636) | 30fps
**Narration:** **Twelve** years on, the families are still waiting.  
*Delivery:* The warmest, most human line. Slow, with a held breath before 'waiting'.

- **Visual:** The departure board from the opening, now dark; one row flips slowly: BEIJING -> blank. Cut to an empty seat in a quiet gate at night. Hold.
- **Transition:** SPLIT-FLAP (reverse) + SLOW PUSH-IN
- **Why:** A bookend: the board that said 239 now flips to blank. Nobody is shown; the empty seat carries the grief without using anyone's face.
- **Motion:** Flaps flip slowly (12 f per letter); the push-in is 4 % over 90 f, almost imperceptible.
- **Texture / FX:** Cool, desaturated, low grain; the lowest-contrast frame of the film.
- **Caption:** Word-by-word, slower reveal.
- **Sound:** Music resolves to one low note; the room tone remains; no hit.
- **Images needed:** N14-01, N14-02
- **Fact:** F13

## N15 | 58.6-61.6 s | f1759-1849 | cut on '' (f1759) | 30fps
**Narration:** [Your name / portfolio tag]  
*Delivery:* Not voiced.

- **Visual:** End card: a radar sweep that finds nothing, then a clean title: the project name and your name in the film's mono + condensed type.
- **Transition:** RADAR SWEEP (empty)
- **Why:** Closes on the film's central image: a sweep with no blip.
- **Motion:** One slow revolution, then the title types on.
- **Texture / FX:** Same radar look as N2, no blip.
- **Caption:** Typed title.
- **Sound:** One last faint ping; music out.
- **Images needed:** (built in code)
- **Fact:** -

## Facts used (verify before publishing)
| Ref | Claim | Source |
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

**Deliberately not stated:** exact radar minutes, handshake times, the passenger/crew split, last radio words, any cause or theory. Departure time is also not stated: our sources confirm the transponder loss in the early hours of 8 March (about 01:20), so the script says 'in the early hours'.

**Unknowns are labelled, not invented.** Imagery of anything not documented (the plane in flight, the search ships, the seabed, the debris on the water) carries a small 'ILLUSTRATION' tag in the first frame of that scene.