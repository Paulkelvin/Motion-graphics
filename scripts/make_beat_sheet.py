"""Generate the MH370 beat sheet (markdown + json) from beat data. Planned timings only: re-time from the real voice-over's
word timestamps (`python -m va audio <id>`) before the final edit."""
import json, re, pathlib

FPS = 30
SEC_PER_WORD = 0.36          # planned narration pace (reference: 0.36 s median word-to-word, 2.26 words/s including pauses)
COMMA = 0.12                 # extra breath after a comma / sentence end
SENT = 0.18

# transitions measured on ref1 (see docs/styles/ref1-transition-mechanics.md); numbers are frames
T = {
 "SIL":  "Silhouette matte (shape = the subject): rises from the bottom over ~14 f, fast start (10/50/90 % at +1 / +4 / +10 f), solid white, then fades into the picture over ~6 f. 20 fps cadence.",
 "PUSH": "Vertical cover push: new scene rises over the old one in ~14 f, strong ease-out (10/50/90 % at +0 / +4.5 / +10.5 f); old scene drifts up only ~15 % as fast.",
 "DOC":  "Document cover push + slow zoom: seam 0.95 -> 0.05 in 17 f, very fast start (10/50/90 % at +1.5 / +4.5 / +11 f), then the page keeps scrolling/zooming.",
 "IRIS": "Top-down circular reveal, STEPPED: area 0.14 -> 0.37 -> 0.61 -> 0.69 in three 3-frame holds (~10 f). The disc centre sits above the frame.",
 "RED":  "Red hit: tint jumps in ONE frame, decays over 7 f while saturation falls to black-and-white and blur releases over 9 f (20 fps).",
 "DIVE": "Scale-through match cut with red hit: dive into a small bright detail (it stays centred), red + blur peak on the swap frame, tint decays 6 f, blur releases 8 f.",
 "CARD": "Card slide-in from the right edge in ~16 f, decelerating (10/50/90 % at +0.6 / +4.3 / +12 f); connector lines already attached.",
 "DRAW": "Hand-drawn stroke: slow lead-in then fast: 10/50/90 % at +7.7 / +10.9 / +14.7 f of a ~20 f window (S-curve, 30 fps).",
 "BLOOM":"Bloom reveal: a soft glow blob grows, brightness peaks (+60 %) on the frame the object resolves inside it (~12 f).",
 "PEEL": "Page peel/curl over ~10 f revealing the next screen.",
 "CUT":  "Hard cut on the word start (+/-150 ms).",
 "BLACK":"Cut to black, hold, sound drops out.",
}

BEATS = [
 # id (assigned later), act, narration, cut_word_idx, pause_after, visual, transition, caption, sound, fact_ref, cadence
 ("","HOOK","A plane carrying two hundred thirty-nine people vanished.",1,0.50,
  "Night sky, no horizon. A white AIRLINER silhouette (original vector) rises from the bottom edge and fills with the night-sky picture.",
  "SIL","Kinetic '239' large on 'two hundred'; rest word-by-word","Low boom on 'plane' (first hit of the film), then 0.5 s near-silence after 'vanished'","F1","20fps"),
 ("","HOOK","Twelve years on, it is still missing.",0,0.30,
  "Date card counts '2014' up to '2026', then settles on 'STILL MISSING' in heavy condensed type.",
  "PUSH","Word-by-word; 'STILL MISSING' as kinetic text","Music bed enters at -10 dB under the voice","F2","20fps"),
 ("","ACT 1: THE LAST NORMAL NIGHT","On March eighth, twenty fourteen, Malaysia Airlines Flight 370 left for Beijing.",1,0.25,
  "Date card '8 March 2014' over an airport apron at night (shallow depth of field, strong vignette, grain), then the route Kuala Lumpur to Beijing is drawn on in one stroke while an ID-style card slides in: 'BOEING 777 / ABOARD: 239' with a red connector line to the route.",
  "DRAW","Word-by-word; labels KUALA LUMPUR / BEIJING in mono","Soft tick on each city label","F3","20fps"),
 ("","ACT 1: THE LAST NORMAL NIGHT","Soon after takeoff, the transponder went silent.",5,0.25,
  "Radar scope: the aircraft's blip with its label; the label disappears.",
  "RED","Word-by-word; 'silent' held 6 f longer","Low boom on 'silent'; music ducks to near zero for 0.4 s","F4","20fps"),
 ("","ACT 1: THE LAST NORMAL NIGHT","Civilian radar lost it.",0,0.0,
  "Same scope, now empty, in black and white after the red hit.",
  "CUT","Word-by-word","","F4","20fps"),
 ("","ACT 1: THE LAST NORMAL NIGHT","Military radar kept tracking something, far off its route.",0,0.35,
  "Map: a dashed red line leaves the planned route (the planned route stays as a faint line).",
  "IRIS","Word-by-word","Rising tone, no hit","F5","20fps"),
 ("","ACT 1: THE LAST NORMAL NIGHT","Then, nothing.",1,0.65,
  "Black. A single dot on the map pulses once and is gone.",
  "BLACK","Kinetic 'NOTHING.' small, centred, 1.2 s","Total silence (music out): the quiet beat before the clue","F5","20fps"),
 ("","ACT 2: THE ONLY CLUE","But a satellite kept making automatic contact with the plane.",2,0.30,
  "Dive into the dot (it becomes a satellite icon); thin rings pulse from it.",
  "DIVE","Word-by-word; 'satellite' kinetic","Music returns with a low pulse","F6","30fps"),
 ("","ACT 2: THE ONLY CLUE","Those faint signals pointed to an arc across the southern Indian Ocean.",0,0.40,
  "Rings tighten into a bright curved line, the arc is drawn on the map; a statement card slides up ('24 March 2014: Malaysia says the flight ended in the southern Indian Ocean') and a red circle is hand-drawn around 'southern Indian Ocean'.",
  "DOC","Word-by-word; red circle draw-on timed to 'Ocean'","One low riser into the next act","F7","30fps"),
 ("","ACT 3: THE SEARCH","Searchers scanned about one hundred twenty thousand square kilometres of seabed.",0,0.25,
  "Sonar grid fills square by square over the arc; counter reads 120,000 km2.",
  "PUSH","Word-by-word; counter as kinetic type","","F8","30fps"),
 ("","ACT 3: THE SEARCH","Nearly three years. Around two hundred million Australian dollars.",0,0.45,
  "Date cards '2014' to '2017' on the left, cost counter on the right.",
  "CUT","Word-by-word","Quiet ticks while the counter runs","F8","30fps"),
 ("","ACT 3: THE SEARCH","They found nothing.",0,0.70,
  "Empty seabed texture, grid fully filled. Hold.",
  "BLACK","Kinetic 'NOTHING.' large (the echo of the first one)","Low boom on 'nothing', then 0.7 s silence","F8","30fps"),
 ("","ACT 3: THE SEARCH","A private company tried again, on a no-find, no-fee deal.",0,0.30,
  "Ship icon sweeps the neighbouring area; contract card slides in: 'NO FIND, NO FEE'.",
  "CARD","Word-by-word","","F9","30fps"),
 ("","ACT 3: THE SEARCH","Nothing.",0,0.55,
  "Same empty seabed, a second grid laid next to the first.",
  "CUT","Kinetic 'AGAIN.'","Short low boom","F9","30fps"),
 ("","ACT 4: THE ONLY PROOF","The only proof came from the sea itself.",0,0.30,
  "Shoreline at dawn, warm amber (the first warm colour in the film).",
  "IRIS","Word-by-word","Music turns warmer","F10","30fps"),
 ("","ACT 4: THE ONLY PROOF","In July twenty fifteen, a wing part washed up on Réunion Island, thousands of kilometres away.",1,0.30,
  "Close-up of a worn aircraft wing section on sand (original or licensed image; no real wreckage photo without rights); a line is drawn on the map from the search area to Réunion with a distance label.",
  "BLOOM","Word-by-word; 'RÉUNION' label","Single soft swell","F11","30fps"),
 ("","ACT 4: THE ONLY PROOF","It was confirmed as part of Flight 370.",0,0.55,
  "Confirmation card ('Confirmed: Boeing 777 flaperon, September 2015') pushes up; red circle on 'Confirmed'.",
  "DOC","Word-by-word","","F10","30fps"),
 ("","ACT 5: NO ANSWER","In twenty eighteen, investigators said they could not determine what happened.",1,0.30,
  "Report cover (original design, not an official logo) peels away to a blank page.",
  "PEEL","Word-by-word","","F12","30fps"),
 ("","ACT 5: NO ANSWER","New searches in twenty twenty-five and twenty twenty-six found nothing too.",0,0.40,
  "Two new small grids on the map, date cards '2025' and '2026'.",
  "CUT","Word-by-word","","F13","30fps"),
 ("","ACT 5: NO ANSWER","Twelve years on, the families are still waiting for answers.",0,0.75,
  "Slow push-in on an empty airport gate seat at night. No people, no faces.",
  "PUSH","Word-by-word, slower reveal (1 word per 0.5 s)","Music resolves; one very quiet low note, no boom","F13","30fps"),
 ("","END","[Your call to action here]",0,0.0,
  "End card: original sign-off with typed title and a call-to-action pill that fills like a loading bar and types the URL.",
  "CUT","Typed in on the card","Music out; soft click as the pill fills","","30fps"),
]

FACTS = {
 "F1": ("239 people on board; Boeing 777; Kuala Lumpur to Beijing", "https://www.cbsnews.com/news/mh370-missing-plane-search-resumes-indian-ocean-infinity-12-years-later"),
 "F2": ("Still missing after 12+ years (latest searches ended without finding the aircraft, early 2026)", "https://www.npr.org/2026/03/09/g-s1-112960/12-years-missing-flight-mh370"),
 "F3": ("Disappeared from air traffic control radar on 8 March 2014", "https://infrastructure.gov.au/infrastructure-transport-vehicles/vehicles/aviation/joint-agency-coordination-centre/timeline"),
 "F4": ("Transponder/Mode S symbol lost, and civilian radar lost it, about 01:20-01:21; sources give slightly different minutes, so the film states no minute", "https://wikipedia.com/wiki/MH370"),
 "F5": ("Military radar kept tracking the aircraft after civilian radar lost it; track length differs between sources, so the film states no duration", "https://www.rte.ie/news/newslens/2018/0529/966788-key-moments-in-hunt-for-mh370"),
 "F6": ("Satellite 'handshake' exchanges with the aircraft were the only information available; basis for the southern route", "https://flightsafety.org/asw-article/manual-inputs/"),
 "F7": ("Malaysia's PM said on 24 March 2014 the flight ended in the southern Indian Ocean (verify date against the Australian timeline)", "https://www.mprnews.org/story/2014/03/24/newsflight-370"),
 "F8": ("Underwater search May 2014-January 2017, about 120,000 km2, about A$200 million (sources give A$150-200M / US$160M; the film says 'roughly two hundred million Australian dollars', so CHECK the ATSB figure before final)", "https://www.atsb.gov.au/mh370/"),
 "F9": ("Ocean Infinity, January-May 2018, 'no find, no fee' (US$70M only on success)", "https://www.aljazeera.com/amp/news/2018/5/29/years-long-search-for-missing-malaysian-airliner-ends"),
 "F10": ("Flaperon found on Réunion late July 2015; confirmed by Malaysia in early August and by French authorities on 4 September 2015", "https://www.npr.org/sections/thetwo-way/2015/09/04/437539081/french-investigators-confirm-wing-fragment-came-from-flight-mh370"),
 "F11": ("Réunion is roughly 4,000 km from the search area", "https://www.irishtimes.com/news/world/asia-pacific/search-area-for-mh370-will-be-unchanged-by-confirmation-of-debris-1.2309268"),
 "F12": ("2018 safety investigation report: unable to determine the cause (released 30/31 July 2018, sources differ)", "https://www.dailysabah.com/asia/2018/07/30/final-report-on-mh370-flight-offers-no-new-clues-unable-to-determine-the-cause-of-disappearance/amp"),
 "F13": ("Ocean Infinity searches 25-28 March 2025 and 31 Dec 2025-23 Jan 2026 (about 7,571 km2): no wreckage; families (Voice370) urge the search to continue", "https://www.pbs.org/newshour/world/renewed-search-for-missing-flight-mh370-comes-up-empty-12-years-later-as-families-press-for-answers"),
}

def words(t): return re.findall(r"[A-Za-z0-9À-ſ'\-]+[,.:?]?", t)

rows, t = [], 0.0
for n_, (bid, act, text, cut_i, pause, vis, trans, cap, snd, fact, cad) in enumerate(BEATS, 1):
    bid = f"B{n_}"
    ws = words(text)
    starts, tt = [], t
    for w in ws:
        starts.append(tt)
        tt += SEC_PER_WORD + (SENT if w.endswith((".", "?", ":")) else COMMA if w.endswith(",") else 0)
    end = tt
    cut_t = starts[min(cut_i, len(starts) - 1)]
    rows.append(dict(id=bid, act=act, narration=text, words=len(ws), start_s=round(t, 2), end_s=round(end, 2), cut_word=ws[min(cut_i, len(ws) - 1)].strip(",.:"),
                     cut_s=round(cut_t, 2), cut_frame=round(cut_t * FPS), start_frame=round(t * FPS), end_frame=round(end * FPS), visual=vis,
                     transition=trans, transition_recipe=T[trans], caption=cap, sound=snd, fact=fact, cadence=cad))
    t = end + pause
total = rows[-1]["end_s"]
nwords = sum(r["words"] for r in rows)

# ---------------------------------------------------------------- markdown
L = []
L.append("# Beat sheet: Flight MH370 (vertical explainer in the ref1 style)\n")
L.append(f"Planned length **{total:.0f} s ({round(total*FPS)} frames at 30 fps)**, **{nwords} words** of narration, **{len(rows)} beats**, 9:16 (720x1280 or 1080x1920).")
L.append("Planned pace 0.36 s per word (the reference's median word-to-word) plus small breaths and the pauses in the table; the reference ran 2.26 words/s including pauses (136 wpm). **All times and cut frames are PLANNED**; after the voice-over is recorded, re-time every cut to the real word starts with `python -m va audio <id>` (cuts land within +/-150 ms of the word that names the new thing).\n")
L.append("## 1. Story in five lines")
L.append("1. **Hook:** a plane with 239 people vanished, and more than twelve years later it is still missing.")
L.append("2. **Act 1, the last normal night:** the flight leaves, the transponder goes silent, civilian radar loses it, military radar keeps seeing something off route. Then nothing.")
L.append("3. **Act 2, the only clue:** automatic satellite contact for hours points to an arc in the southern Indian Ocean.")
L.append("4. **Act 3, the search:** about 120,000 km2 of seabed searched over nearly three years, then a private 'no find, no fee' search. Both find nothing.")
L.append("5. **Act 4 and 5, proof and no answer:** a wing part washes up on Réunion and is confirmed; investigators cannot determine what happened; new searches in 2025 and 2026 find nothing; the families are still waiting.\n")
L.append("**Tone rules.** Facts only, no theories presented as findings (no 'hijack', 'pilot', 'shot down' claims), no re-creation of the crash, no faces or names of passengers or crew, no invented dialogue or last radio words (not confirmed in our sources). Say 'investigators could not determine', not 'we know'. Disclose AI-generated imagery in the description.\n")
L.append("## 2. Beat table")
L.append("| Beat | Time (s) / frames | Narration (cut word in bold) | Visual | Transition | Caption | Sound | Fact |")
L.append("|---|---|---|---|---|---|---|---|")
for r in rows:
    ws = words(r["narration"]); i = min([k for k, w in enumerate(ws) if w.strip(',.:') == r["cut_word"]] or [0])
    nar = " ".join(f"**{w}**" if k == i else w for k, w in enumerate(ws))
    L.append(f"| {r['id']} ({r['act'].split(':')[0].title() if r['act']!='END' else 'End'}) | {r['start_s']:.1f}-{r['end_s']:.1f} s<br>f{r['start_frame']}-{r['end_frame']}<br>cut f{r['cut_frame']} | {nar} | {r['visual']} | {r['transition']} | {r['caption']} | {r['sound'] or '-'} | {r['fact'] or '-'} |")
L.append("\n## 3. Transition recipes used (measured on the reference)")
used = sorted({r["transition"] for r in rows}, key=lambda k: list(T).index(k))
for k in used:
    n = sum(1 for r in rows if r["transition"] == k)
    L.append(f"- **{k}** (x{n}): {T[k]}")
L.append("\nTransition mix: " + ", ".join(f"{k} {sum(1 for r in rows if r['transition']==k)}" for k in used) + f". Hard cuts are {round(100*sum(1 for r in rows if r['transition'] in ('CUT','BLACK'))/len(rows))} % of beats (reference: about one in four).")
L.append("\n## 4. Meaning map (why each transition is where it is)")
L.append("- **Silhouette matte = the unknown takes shape** (B1). The aircraft shape rises as a white mask, then becomes the night sky: we start with the shape of the thing we cannot find.")
L.append("- **Red hit = something just broke** (B4). Used once, on 'silent'.")
L.append("- **Iris from the top = a new place or a new angle** (B6 to the map, B15 to the shore).")
L.append("- **Dive (scale-through) = the tiny signal becomes the big clue** (B8).")
L.append("- **Document push + red circle = evidence** (B9, B17).")
L.append("- **Black and silence = the weight beats** (B7, B12, B14). Nothing else in the film is allowed to be quiet, so these land.")
L.append("- **Colour script:** cool navy for night and radar, red only for loss, desaturated teal-grey for the search, **first warm amber at B15** when real proof appears, then back to cool for the unanswered ending.\n")
L.append("## 5. Style settings to apply (all measured on the reference)")
L.append("- **Captions:** one word at a time, monospace, white on a small dark rounded box, centred at **y 71 %**, text height about **3.2 %** of frame height; words swap on word starts.")
L.append("- **Kinetic type** for four moments only: '239', 'STILL MISSING', 'NOTHING.', 'AGAIN.'. Heavy condensed face, slight distress texture, built word by word.")
L.append("- **Cadence:** the first seven beats (B1-B7) at **20 fps** (every frame with f mod 3 = 1 repeats the previous: `f - (f % 3 === 1 ? 1 : 0)`), the rest at **30 fps**, as in the reference's first third (the first 22 s here).")
L.append("- **Pacing:** each beat is built from 2-3 shots or overlay changes so the average shot stays near 1.7 s (the reference's mean); the longest holds (about 2 s) on the evidence beats, bursts of 0.3-0.8 s on the radar and map beats.")
L.append("- **Finish:** halftone dots + film grain (sigma about 5), strong vignette (corners about 0.5 of centre), soft bloom on lights; neon-red only on loss labels.")
L.append("- **Audio:** voice about -17.7 LUFS integrated, music ducked at least 10 dB under the voice, boom hits only on B1, B4, B12 (and a short one on B14); true peak kept under -1 dBTP (the reference peaked at -0.1).\n")
L.append("## 6. Facts and sources to verify before recording")
L.append("Facts below were checked against web sources on the day this was written; sources disagree in places, which is why the film states **no exact minutes** for the radar events.\n")
L.append("| Ref | Claim used | Source |"); L.append("|---|---|---|")
for k, (c, u) in FACTS.items():
    L.append(f"| {k} | {c} | {u} |")
L.append("\n**Deliberately not used (could not be confirmed):** the passenger/crew split, the last radio words, exact handshake times, the exact radar minutes, any cause or theory. If you want any of these, check the Malaysian safety investigation report and the ATSB documents first.")
L.append("\n**Re-check right before publishing:** whether any new search has started or ended since March 2026 (our latest source is dated March 2026) and the exact A$ cost of the search (F8).")
L.append("\n## 7. Assets to prepare (all original or licensed)")
L.append("- Vector graphics (draw ourselves): airliner silhouette, world/regional map with routes, radar scope, satellite icon, signal rings, sonar grid, ship, report cover, ID-style cards, end card.")
L.append("- Images (AI-generated or licensed, consistent lighting per act): night airport apron, empty gate seat, empty seabed texture, shoreline at dawn, worn wing section on sand. No real wreckage photos or victim images without rights.")
L.append("- Fonts: a monospace for captions; a heavy condensed for kinetic type; a light geometric sans for date cards.")
L.append("- Audio: calm, low drone bed; 3-4 low hits; soft ticks; our own voice-over (record first, then re-time).")
L.append("\n## 8. Build order")
L.append("1. Lock the script and the fact table; record the voice-over. 2. Run `va audio` for word timestamps and re-time `docs/scripts/mh370-beats.json`. 3. Build the 12 reusable transitions from the kit (`remotion-app/src/Kit.tsx`, replay measured curves) with our own graphics. 4. Assemble beats with cuts on word starts and the 20/30 fps cadence. 5. Add captions, kinetic type, grain/halftone/vignette. 6. Mix. 7. Render, then compare cut frames and curves against this sheet.")

pathlib.Path("docs/scripts").mkdir(parents=True, exist_ok=True)
pathlib.Path("docs/scripts/mh370-beat-sheet.md").write_text("\n".join(L))
json.dump(dict(fps=FPS, planned=True, total_seconds=total, words=nwords, beats=rows, facts={k: dict(claim=c, source=u) for k, (c, u) in FACTS.items()}),
          open("docs/scripts/mh370-beats.json", "w"), indent=1)
print(f"{len(rows)} beats, {nwords} words, {total:.1f} s ({round(total*FPS)} f)")
for r in rows: print(f"{r['id']:>4} {r['start_s']:>5.1f}-{r['end_s']:<5.1f} cut f{r['cut_frame']:>4} {r['transition']:<5} {r['cadence']}  {r['narration'][:60]}")
