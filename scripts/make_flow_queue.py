"""Build the Flow generation queue (images + the 5 image-to-video clips) for MH370 chunk 1. Self-contained prompts."""
import json, pathlib
H = ("Soft matte cinematic documentary still, slightly lifted blacks, medium exposure, gentle bloom on lights, warm natural colour with teal-navy shadows, "
     "shallow depth of field, clean image with no grain or noise, no text, no logos, no watermarks, no recognisable faces, vertical 9:16 with empty space in the lower third. ")
S = {
"S0":"An empty airport apron at night in light rain, one unmarked white widebody twin-engine airliner parked in the distance under floodlights, wet tarmac reflecting amber lights, low mist, long lens compression.",
"N1-01":"View from inside an empty airport gate lounge at night through a large rain-streaked window: dark empty seat backs in the foreground, a wet apron with ground equipment in the middle distance, an unmarked white widebody airliner under floodlights far away. Raindrops on the glass in sharp focus, the plane softly out of focus.",
"N1-02":"A dim empty airport concourse at night, polished floor reflecting ceiling lights, a large blank dark wall panel at upper centre where a departure board would hang (completely blank), deep perspective, a faint blue glow from out of frame.",
"N1-03":"Extreme close-up of a hand holding a paper boarding pass at an airport gate at night, the pass showing only an abstract barcode and blank coloured bands with no readable words, warm amber side light, a blurred glowing gate window behind. Hand only.",
"N1-04":"A night runway seen from a low angle behind an unmarked white WIDEBODY twin-engine airliner with a long fuselage and very large engines, nose pointing away from the camera, just lifting off, rows of white and amber runway lights converging ahead, wet surface reflecting them, mist.",
"N1-05":"Extreme close-up of raindrops running down a window at night, out-of-focus amber and teal airport lights behind forming soft bokeh circles, the drops tack-sharp.",
"N1-06":"A plain round wall clock in a dim airport corridor at night showing 1:20, the minute hand sharp and the rest soft, a faint blue light from the left, a simple clean dial.",
"N1-07":"A rolling luggage cart wheel in a shallow puddle on a night apron, ripples spreading outward, amber light reflected in the water.",
"N1-08":"Macro of a plain silver airport trolley handle with a single bead of rain on it, background bokeh of amber lights.",
"N1-09":"A line of empty gate seats in a dim lounge receding in perspective, one seat lit by a pool of warm light.",
"N2-01":"A dim air traffic control room at night from behind and above: rows of empty chairs, large monitors glowing blue-green with abstract data, two small dark silhouettes of controllers far away, amber desk lamps. No readable text on any screen.",
"N2-02":"Close-up of an old round green phosphor radar screen in a dark room, the screen nearly empty except for faint concentric rings and a soft glow, glass reflections of a dim room on top, the bezel and knobs softly out of focus, composition centred on the screen.",
"N2-03":"Extreme close-up of an anonymous hand resting on a dark control console with small illuminated buttons and a trackball, amber and green indicator lights reflecting on the skin, everything else deeply out of focus.",
"N2-04":"A modern flat monitor on a control-room desk in a dark room showing only soft static noise and faint interference lines, cold blue-grey glow on the desk, a ceiling lamp reflected in the glass, the mood of a signal lost.",
"N2-05":"A single small red indicator lamp on a dark panel, glowing weakly as if going out, shallow depth of field.",
"N2-06":"Dust floating in a beam of cold light from a monitor in a dark room.",
"N3-01":"A large rotating radar antenna on a ridge at night against a cloudy sky, red aircraft warning lights glowing, a low concrete building below with one lit window, a hint of mist.",
"N3-02":"A dim operations room lit in amber, large wall monitors glowing orange with abstract tracks and no readable text, two silhouettes of operators with headsets seen from behind, a map table at the edge of the frame, rich amber haze.",
"N3-03":"Top-down view of an aviation paper chart on a table at night, a pencil, brass dividers and a steel ruler across it, a few push pins, thin printed coastlines and dotted printed routes with no readable words, warm lamp light from the upper left.",
"N3-04":"Macro of a paper chart with a dotted printed route line running across the frame, one pin head in sharp focus, the rest softly blurred, fine paper fibre texture, warm lamp light.",
"N3-05":"Macro of a pencil tip and a faint graphite line on paper, warm lamp light.",
"N3-06":"Headphones hanging on a hook in a dim control room, rim-lit in amber.",
"C1":"A flat monitor on a desk in a control room seen straight on, the screen glowing a flat neutral light grey with clean sharp rectangular edges and all four corners clearly visible, a keyboard softly out of focus in front, warm lamp glow at the side.",
"C2":"A wide display mounted on the wall of a dim operations room, the screen a flat neutral light grey with sharp clean edges and four visible corners, seen from a slightly low angle, amber light on the wall around it.",
"C3":"An open laptop on a desk at night, the screen a flat neutral light grey with clean edges and all four corners visible, hands resting on the keyboard out of focus.",
"C4":"A hand holding a smartphone upright in an airport lounge, the screen a flat neutral light grey with sharp rounded-rectangle edges and clear corners, background softly blurred with amber lights.",
"C5":"A corkboard in a dim room with three blank printed photographs pinned to it at slightly different angles (each a flat neutral light grey rectangle with a thin white border), red string connecting the pins, a desk lamp glow from the side.",
"C6":"Top-down view of an open manila folder on a desk with one blank off-white sheet of paper lying flat on top, an ink stamp pad and a red pen nearby, warm lamp light from the upper left.",
"C7":"A flat-screen TV mounted on a wall in a quiet airport gate lounge at night, the screen a flat neutral dark grey with clean sharp edges and four visible corners, empty seats in front, soft amber and teal light.",
"C8":"The console of a survey ship's control room at night, a large screen a flat neutral dark grey with sharp clean edges and four visible corners, rows of dim buttons and a mug beside it, dark ocean visible through a window.",
}
V = {
"N1-04":"The unmarked widebody airliner accelerates AWAY from the camera straight down the wet runway, nose pointing away, runway lights streaming past on both sides, then rotates and lifts off, landing gear retracting. Camera fixed low behind the aircraft. Light rain falling straight down. No cuts, no text.",
"N3-01":"The large radar antenna rotates slowly and steadily clockwise; clouds drift behind it; the red warning lights blink; the camera creeps in a few percent. No cuts, no text.",
"N1-05":"Raindrops slowly run down the window glass, a few new drops forming; the out-of-focus amber and teal lights behind drift softly. Camera static. No cuts, no text.",
"N1-01":"Slow push-in toward the window; raindrops slide down the glass; far apron lights flicker softly. The parked airliner stays still. No cuts, no text.",
"N2-06":"Dust floats slowly through the cold light beam from the monitor; the beam shimmers slightly. Camera static. No cuts, no text.",
}
order = ["S0"] + [k for k in S if k != "S0"]
REF = {  # reference images to attach (earlier results), so objects and places look the same across shots
    "N1-01": ["S0"], "N1-04": ["S0", "N1-01"],                       # same widebody aircraft
    "N2-02": ["S0", "N2-01"], "N2-03": ["S0", "N2-01"], "N2-04": ["S0", "N2-01"], "N2-05": ["S0", "N2-01"], "N2-06": ["S0", "N2-01"],   # same control room
    "N3-04": ["S0", "N3-03"], "N3-05": ["S0", "N3-03"],             # same chart, table and lamp
}
q = [dict(order=i + 1, id=k, kind="image", aspect="9:16", variants=4, reference_images=([] if k == "S0" else REF.get(k, ["S0"])), prompt=H + S[k], save_as=f"{k}.png") for i, k in enumerate(order)]
n = len(q)
for j, (k, p) in enumerate(V.items(), 1):
    q.append(dict(order=n + j, id=f"{k}_video", kind="image_to_video", source_image=f"{k}.png", model="Veo 3.1 Fast", duration_seconds=8, aspect="9:16", credits_each=20, prompt=p, save_as=f"{k}_veo.mp4"))
out = pathlib.Path("docs/projects/mh370"); (out / "flow-queue.json").write_text(json.dumps(dict(
    notes=["Images in Flow are free (until a rate limit); only videos cost credits (20 each, 5 clips = 100).",
           "Generate S0 first, pick the best, use it as the reference image for the rest if Flow allows.",
           "Save the best 1-2 variants per prompt as <id>.png (second variant <id>_b.png). Do not rename anything else.",
           "Stop and ask the person on any login, captcha, rate-limit or policy message. Never enter passwords."], items=q), indent=1))
print(len(q), "items:", sum(1 for x in q if x["kind"] == "image"), "images,", sum(1 for x in q if x["kind"] != "image"), "videos")
