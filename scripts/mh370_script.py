"""Generate the 60-second MH370 script as beat cards (markdown + json). Planned timings: re-time to the real voice-over later."""
import json, re, pathlib

FPS = 30
SPW = 0.36            # seconds per spoken word (reference median word-to-word)
COMMA, SENT = 0.12, 0.20
OUT = pathlib.Path("docs/projects/mh370"); OUT.mkdir(parents=True, exist_ok=True)

# id, narration, cut_word_idx, pause_after, delivery, visual, transition, why, motion, texture, caption, sound, assets, fact, cadence
B = [
("N1", "Two hundred thirty-nine people boarded a flight to Beijing. It never landed.", 9, 0.45,
 "Calm, factual, a touch of weight on 'never'. Slightly slower on the last three words.",
 "A split-flap departure board in a dark terminal: the BEIJING row flips into place, the passenger counter flips 000 -> 239 digit by digit. Cut to the gate window: an unmarked widebody parked in apron light, rain beading on the glass.",
 "SPLIT-FLAP FLIP into WINDOW PUSH-IN",
 "A departure board is the most 'ordinary travel' object there is, so the story starts in normal life. The flaps stopping on 239 makes the number physical. It also becomes the bookend: the board returns, empty, in the last beat.",
 "Flaps flip with 3D rotateX and a hard stop-click (6-8 frames per digit, staggered 3 f); then a slow 6 % push-in on the window with 2.5D parallax (glass reflections, seat backs, plane at three depths).",
 "35mm night grain (sigma ~5), cool teal-navy, sodium-amber highlights, strong vignette, subtle halation on the apron lights. 20 fps cadence.",
 "Kinetic '239' (the flaps ARE the type); then word-by-word caption at y 71 %, 3.2 % text height, mono.",
 "Low sub-hit on 'never', then 0.45 s near-silence. Room tone and a distant jet spool underneath.",
 "S0, N1-01, N1-02, N1-03", "F1", "20fps"),
("N2", "In the early hours of March eighth, twenty fourteen, its transponder went silent.", 10, 0.30,
 "Level, observational. 'silent' lands a half-beat early and is not stressed.",
 "Radar scope, phosphor green on near-black. One blip with a label (MH370) travels along a faint route. On 'silent' the label tears apart with a signal-loss glitch (horizontal slices, RGB split) and the blip stops updating: only a fading afterglow remains.",
 "SIGNAL-LOSS GLITCH (+ red hit)",
 "Glitch is reserved for the moment information is lost, so the audience learns the grammar: glitch = data lost. It is also literally what a transponder dropout looks like on a screen. One red frame marks the break (measured on the reference: tint jumps in one frame, decays over ~7 f, desaturates to B&W).",
 "Radar sweep rotates (one revolution per 2 s). Label tracks the blip, then jitters 3 f, slices shift +/-12 px for 4 f, RGB split 6 px, one red frame, then the picture drains to monochrome over 7 f.",
 "CRT scanlines (2 px), phosphor bloom, slight barrel curvature, grain; the glitch adds block noise. 20 fps cadence.",
 "Word-by-word; 'silent' held 6 frames longer.",
 "Soft radar ping every 2 s; on 'silent' the ping stops mid-cycle, a low boom hits and the music ducks to ~0 for 0.4 s.",
 "N2-01, N2-02, N2-03", "F4", "20fps"),
("N3", "Civilian radar lost it. Military radar kept tracking something, far off its route.", 5, 0.35,
 "Slightly quicker; the second sentence builds, ends on 'route' with a small lift.",
 "Split into two radar views. Left (civilian): empty. Right (military): a single amber return, drifting well off the planned route (a dashed grey line); a red dotted track draws itself after it. Paper chart and plotting pins as insert shots.",
 "RADAR-SWEEP WIPE",
 "The rotating beam physically 'reveals' the next picture: we are literally looking through the radar. It also lets the same shape (the sweep) connect two shots without a cut.",
 "A conic-gradient beam sweeps 360 degrees in 14 frames, leaving a phosphor trail that is the reveal mask. The red track is a stroke draw-on (slow lead-in, fast middle, S-curve, ~20 f).",
 "Amber phosphor for military view vs green for civilian, so colour carries 'who sees what'. Dust specks, paper grain on the chart insert.",
 "Word-by-word; two small labels CIVILIAN / MILITARY in mono.",
 "Two different ping pitches (civilian high, military low). Quiet paper rustle on the chart insert.",
 "N3-01, N3-02, N3-03, N3-04", "F5", "20fps"),
("N4", "Then, nothing.", 1, 0.80,
 "Dropped in pitch and speed. A full breath before 'nothing'.",
 "Black. One ping ring expands from the centre, thins, and is gone.",
 "BLACK + PING RING",
 "The first of three 'weight' beats. The ring is the film's motif: a signal going out. Here it finds nothing.",
 "Ring radius eases out over 24 f while its stroke thins to 0; the final frame is pure black for 8 f.",
 "None; clean black on purpose (no grain, so the silence reads as emptiness).",
 "Small kinetic 'NOTHING.' fades in under the ring, 1.2 s.",
 "Everything drops out. Only one sine ping and its decay. This is the quietest second of the film.",
 "", "F5", "20fps"),
("N5", "One thread remained: a satellite, in automatic contact for hours.", 3, 0.30,
 "Brighter, a little hopeful; 'hours' stretched.",
 "The black ring becomes a distant dot over the planet: we dive into the dot and it resolves into a satellite hanging above the curved night Earth; thin handshake rings pulse down toward a lone point on the surface.",
 "SCALE-THROUGH DIVE (match cut: dot -> satellite)",
 "A shape match: the dot at the end of N4 is the same dot we dive into, so the clue literally grows out of the nothing. Colour turns from red/green to cold blue, the first calm colour in the film.",
 "Zoom 1 -> 14x over 22 f with a small red-to-blue hit on the swap frame (blur peak on the swap, releases over 8 f), then a slow orbital drift (0.5 deg per second) with parallax stars.",
 "Cold blue, star grain, lens dirt, light bloom on the satellite's panels.",
 "Word-by-word; 'satellite' kinetic.",
 "Music returns with a low pulse; each handshake ring has a soft sonar tick.",
 "N5-01, N5-02", "F6", "30fps"),
("N6", "It pointed to an arc across the southern Indian Ocean.", 5, 0.35,
 "Clear, almost a reveal; 'arc' gets a slight rise.",
 "Orthographic globe, camera orbiting down the Earth toward the southern Indian Ocean. A bright arc draws itself across the water; a red circle is hand-drawn around the words 'SOUTHERN INDIAN OCEAN' on a statement card that slides up.",
 "GLOBE ORBIT + DOCUMENT PUSH + RED CIRCLE DRAW-ON",
 "The orbit gives scale (it is a huge place); the document push and hand-drawn circle are the 'evidence' grammar we reuse for every official fact.",
 "Camera orbit 60 degrees over 54 f, ease-out; arc stroke draws in 24 f; card slides in 16 f; circle drawn in ~7 f after a slow lead-in.",
 "Matte globe, night-side city-light specks, film grain, paper texture on the card.",
 "Word-by-word; card text in mono, circle in red.",
 "A slow rising riser; soft 'pen on paper' sound as the circle is drawn.",
 "N6-01, N6-02", "F7", "30fps"),
("N7", "Searchers swept a hundred and twenty thousand square kilometres of seabed. Nearly three years. Nothing.", 0, 0.45,
 "Measured, a steady drumbeat; the final 'Nothing.' is flat and short.",
 "Underwater descent through dark water into a bathymetric landscape drawn as glowing contour lines; a sonar grid fills square by square with a rolling sweep; counters run: 120,000 km2 and 2014 -> 2017.",
 "CONTOUR-LINE MORPH + SONAR GRID FILL",
 "The seabed is the story's setting, and contour lines are how people actually map it. A grid filling square by square feels like effort and time passing, and a counter sells the scale. The film ends this beat on an empty grid.",
 "Contours grow outward from the camera with a staggered 2 f delay per ring; the sonar sweep moves across the grid; the counter eases out over 60 f; descent is a slow dolly with floating particles.",
 "Deep blue-black water, marine snow particles, caustic light from above fading with depth, grain.",
 "Counters as kinetic type (mono + heavy condensed); caption word-by-word.",
 "Low pressure drone, sonar ping per row of the grid; 'Nothing.' gets a low boom and 0.7 s silence.",
 "N7-01, N7-02, N7-03", "F8", "30fps"),
("N8", "A private company tried too, no find, no fee. Nothing.", 0, 0.60,
 "Slight dryness on 'no find, no fee'. 'Nothing.' is the same flat delivery as before, so it echoes.",
 "A survey ship at night; a small underwater vehicle drops away on its tether. A second grid lays itself beside the first. A contract card slides in: 'NO FIND, NO FEE'.",
 "CARD SLIDE-IN + SECOND GRID",
 "Repeating the grid shows the repeat effort; the identical empty result is the point. The card is the same slide-in grammar used for every 'document' so the viewer reads it instantly.",
 "Card slides in over 16 f; second grid fills in 40 f beside the first; the camera pulls back to show both empty.",
 "Same deep blue as N7 so the two searches read as one world; ship lights bloom.",
 "Word-by-word; 'NOTHING.' echo.",
 "Short low boom on the second 'Nothing', the lightest of the three.",
 "N8-01, N8-02", "F9", "30fps"),
("N9", "Then the sea gave something back.", 0, 0.30,
 "A breath of warmth. Slower, a slight smile in the voice, not sentimental.",
 "A single ping ring starts on the dark water and, as it grows, it becomes ripples around a floating piece of debris at dawn; warm light breaks across the surface.",
 "RIPPLE MATCH CUT (ping ring -> water ripple) + LIGHT LEAK FLASH",
 "The film's motif (the ping ring) turns into a real ripple, so the signal that found nothing finally finds something. The first warm light in the film announces proof.",
 "Ring-to-ripple: same circle, crossfade over 8 f while the colour shifts cool -> amber; a 6 f light leak flares from the right edge; camera floats down to the water.",
 "First warm palette: amber and pale gold, soft halation, less vignette.",
 "Word-by-word.",
 "Music turns warmer; a single soft swell; a gentle water sound under the ripples.",
 "N9-01, N9-02", "F10", "30fps"),
("N10", "In July twenty fifteen, a wing part washed up on Réunion Island.", 1, 0.30,
 "Clear and exact; this is the factual anchor of the film.",
 "A shoreline: a weathered aircraft part half-buried in sand, barnacles on the surface; macro of its edge. The camera pulls out to a map with a line drawn from the search area to Réunion and a distance label.",
 "BLOOM REVEAL + MAP DRAW-ON",
 "Bloom lets the object appear out of light (it 'surfaces'). The line on the map then answers 'how far did it travel?' without a word.",
 "Glow blob grows over 12 f while the object resolves inside it (brightness peak +60 % on the swap frame); map line draws in 20 f with the S-curve; label counts up.",
 "Warm sand, salt haze, soft grain; slightly lifted blacks (the film's lightest scene).",
 "Word-by-word; 'RÉUNION' label in mono.",
 "Waves, wind, gulls far away; a slow tonal note.",
 "N10-01, N10-02, N10-03", "F11", "30fps"),
("N11", "Confirmed: Flight 370.", 0, 0.45,
 "Flat, firm; no drama.",
 "A confirmation card pushes up over the beach; a red circle is hand-drawn around 'CONFIRMED'; a paper stamp lands.",
 "DOCUMENT PUSH + STAMP",
 "Same evidence grammar as N6 (document + red circle) but with the stamp as the full stop: proof, finally. Repetition teaches the viewer what 'official' looks like.",
 "Seam rises 0.95 -> 0.05 in 17 f (very fast start, long tail); stamp scales 1.4 -> 1.0 in 4 f with a 2 f screen shake.",
 "Paper grain, ink bleed on the stamp, slight rotation 3 degrees.",
 "Typed text on the card; stamp in red.",
 "Paper slap + stamp thud (a real, short, dry sound).",
 "N11-01", "F10", "30fps"),
("N12", "Investigators could not determine what happened.", 0, 0.55,
 "Quiet and level. No emotion tag beyond a measured, grave tone.",
 "A report cover lifts and peels away like a page, revealing an empty page; the only text left types out and one line is struck through.",
 "PAGE PEEL",
 "A peel shows something being removed from view: the answer is not on the page. It is the only 3D-feeling move in the film, so it stands out.",
 "Peel curl advances over 10 f; the revealed page is blank; typed line fades out letter by letter.",
 "Desaturated, B&W tone returning, strong vignette.",
 "Word-by-word; the typed line is the caption for this beat.",
 "Paper sound, a long low note; the room goes still.",
 "N12-01, N12-02", "F12", "30fps"),
("N13", "New searches in twenty twenty-five and twenty twenty-six found nothing.", 0, 0.45,
 "Even; the last two words land slowly.",
 "The map returns: two small new grids appear, a ping ring from each grows, fades, and finds nothing. Date cards 2025 / 2026 slide in.",
 "PING RINGS (stepped) + DATE CARDS",
 "The motif returns for the last time: the rings are smaller and fainter than in N4 (hope is thinner). Stepped, 3-frame-hold ring growth is taken from the reference's iris, it makes the rings feel mechanical, like a search that keeps running.",
 "Rings grow in 3-frame holds (area 0.14 -> 0.37 -> 0.61 -> 0.69), 2 rings offset by 9 f; date cards slide in over 16 f.",
 "Cold navy again, less grain, thin lines.",
 "Word-by-word.",
 "Two tiny pings, each fainter than the last.",
 "N13-01", "F13", "30fps"),
("N14", "Twelve years on, the families are still waiting.", 0, 0.90,
 "The warmest, most human line. Slow, with a held breath before 'waiting'.",
 "The departure board from the opening, now dark; one row flips slowly: BEIJING -> blank. Cut to an empty seat in a quiet gate at night. Hold.",
 "SPLIT-FLAP (reverse) + SLOW PUSH-IN",
 "A bookend: the board that said 239 now flips to blank. Nobody is shown; the empty seat carries the grief without using anyone's face.",
 "Flaps flip slowly (12 f per letter); the push-in is 4 % over 90 f, almost imperceptible.",
 "Cool, desaturated, low grain; the lowest-contrast frame of the film.",
 "Word-by-word, slower reveal.",
 "Music resolves to one low note; the room tone remains; no hit.",
 "N14-01, N14-02", "F13", "30fps"),
("N15", "[Your name / portfolio tag]", 0, 0.0,
 "Not voiced.",
 "End card: a radar sweep that finds nothing, then a clean title: the project name and your name in the film's mono + condensed type.",
 "RADAR SWEEP (empty)",
 "Closes on the film's central image: a sweep with no blip.",
 "One slow revolution, then the title types on.",
 "Same radar look as N2, no blip.",
 "Typed title.",
 "One last faint ping; music out.",
 "", "", "30fps"),
]

FACTS = json.load(open("docs/scripts/mh370-beats.json"))["facts"]

def words(t): return re.findall(r"[A-Za-z0-9À-ſ'\-]+[,.:?]?", t)

rows, t = [], 0.0
for (bid, text, ci, pause, deliv, vis, trans, why, motion, tex, cap, snd, assets, fact, cad) in B:
    ws = words(text) if bid != "N15" else []
    starts, tt = [], t
    for w in ws:
        starts.append(tt); tt += SPW + (SENT if w.endswith((".", "?", ":")) else COMMA if w.endswith(",") else 0)
    if bid == "N15": tt = t + 3.0
    cut_t = starts[min(ci, len(starts) - 1)] if starts else t
    rows.append(dict(id=bid, narration=text, words=len(ws), start=round(t, 2), end=round(tt, 2), cut_s=round(cut_t, 2), cut_f=round(cut_t * FPS),
                     start_f=round(t * FPS), end_f=round(tt * FPS), cut_word=(ws[min(ci, len(ws) - 1)].strip(",.:") if ws else ""),
                     delivery=deliv, visual=vis, transition=trans, why=why, motion=motion, texture=tex, caption=cap, sound=snd, assets=assets, fact=fact, cadence=cad))
    t = tt + pause
total = rows[-1]["end"]; nw = sum(r["words"] for r in rows)

L = []
L.append("# MH370: 60-second script (beat cards)\n")
L.append(f"Planned **{total:.0f} s ({round(total*FPS)} f at 30 fps)**, **{nw} spoken words**, **{len(rows)} beats**, 9:16. All timings are PLANNED and will be re-timed to the real voice-over (word timestamps).\n")
L.append("Each card says what we see, which transition carries it, **why that transition**, how it moves, the texture, the caption, the sound, which images it needs, and which verified fact it rests on (table at the end).\n")
for r in rows:
    ws = words(r["narration"]) if r["words"] else []
    i = next((k for k, w in enumerate(ws) if w.strip(',.:') == r["cut_word"]), 0)
    nar = " ".join(f"**{w}**" if k == i else w for k, w in enumerate(ws)) or r["narration"]
    L.append(f"## {r['id']} | {r['start']:.1f}-{r['end']:.1f} s | f{r['start_f']}-{r['end_f']} | cut on '{r['cut_word']}' (f{r['cut_f']}) | {r['cadence']}")
    L.append(f"**Narration:** {nar}  \n*Delivery:* {r['delivery']}\n")
    L.append(f"- **Visual:** {r['visual']}")
    L.append(f"- **Transition:** {r['transition']}")
    L.append(f"- **Why:** {r['why']}")
    L.append(f"- **Motion:** {r['motion']}")
    L.append(f"- **Texture / FX:** {r['texture']}")
    L.append(f"- **Caption:** {r['caption']}")
    L.append(f"- **Sound:** {r['sound']}")
    L.append(f"- **Images needed:** {r['assets'] or '(built in code)'}")
    L.append(f"- **Fact:** {r['fact'] or '-'}\n")
L.append("## Facts used (verify before publishing)")
L.append("| Ref | Claim | Source |"); L.append("|---|---|---|")
for k, v in FACTS.items(): L.append(f"| {k} | {v['claim']} | {v['source']} |")
L.append("\n**Deliberately not stated:** exact radar minutes, handshake times, the passenger/crew split, last radio words, any cause or theory. "
         "Departure time is also not stated: our sources confirm the transponder loss in the early hours of 8 March (about 01:20), so the script says 'in the early hours'.")
L.append("\n**Unknowns are labelled, not invented.** Imagery of anything not documented (the plane in flight, the search ships, the seabed, the debris on the water) carries a small 'ILLUSTRATION' tag in the first frame of that scene.")
(OUT / "02-script-60s.md").write_text("\n".join(L))
json.dump(dict(fps=FPS, planned=True, total_seconds=total, words=nw, beats=rows), open(OUT / "mh370-script-60s.json", "w"), indent=1)
print(f"{len(rows)} beats, {nw} words, {total:.1f} s")
for r in rows: print(f"{r['id']:>4} {r['start']:>5.1f}-{r['end']:<5.1f} cut f{r['cut_f']:>4}  {r['transition'][:42]:<42} {r['narration'][:55]}")
