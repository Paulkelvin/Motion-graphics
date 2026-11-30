# ref1: animation inside pictures ("nested motion"), systematic scan

Method: `va/nested.py` removes camera motion from the optical flow (robust affine fit per frame), then tracks whatever still moves on its own. 320 raw fragments merged into 113 local events; 64 strong ones were looked at in crop strips (`analysis/nest_sel_*.jpg`), plus every-frame views of each transition and screen sequence. Frame numbers are 0-based, +/-3 f unless measured elsewhere.

## Big correction
**Much of the reference is moving VIDEO, not stills with camera moves.** Examples: the arrest (f360-440: hands, heads and shoulders move, officers turn), curtains swaying (f50-70), blinds shimmering (f76-86), hotel scenes with camera drift (f450-540), the officer's face (f416-425), the sunset/GTA footage (f1020-1049). The dot screen sits on top of all of it. For our film, key shots should therefore be **image-to-video clips from Flow (Veo)**, not only 2.5D parallax on stills.

## Categories of nested motion found
| # | Type | Examples in ref1 (frames) |
|---|---|---|
| A | **Native motion inside an AI clip** | arrest and officers f360-440; curtains f50-70; blinds f76-86; hotel room drift f450-540; officer close-up f416-425; hands/fire stick f600-660 |
| B | **Text that lives in the scene** | red neon "One Teenager" rises across the building f17-29; "Lapsus$ Group" neon label f228-264; "Hacked GTA VI" sign f48-75 |
| C | **Cards and inset pictures with connectors** | mugshot card slides in with red lines f196-212, holds, rides out with the scene f266-280 |
| D | **Highlight overlays that follow the subject** | pulsing red halo around the man's head f448-496; ghost white silhouette pulse f180-181; white arrow pop f40-44 |
| E | **Screen replacement (UI on a monitor/TV)** | loading bar + percentage + code panel + sheen sweep f80-146 and f756-804; forum page fold-in f804-812; page peel f889-899; thumbnail grid pop-in f900-916; "90+ CLIPS" counter f916-948 |
| F | **Picture inside a picture** | retro TV showing the previous scene with a cursor click f1218-1256; mugshot inside the card |
| G | **Document as a camera subject** | headline slides up f1129-1145; fast scroll with motion blur and focus shifts f1150-1205; pink highlight bar then red circle drawn on f1170-1190 |
| H | **Typography builds** | caption words swap at word starts f360-996; "DAYS / LATER / POLICE ARRESTED / HIM A9AIN" built line by line f1056-1110; sunset list "He / Exposed / GTA / 6's / Female / Lead" f953-1025 |
| I | **Lighting and glow animation** | lamp bloom on the end card f1208-1226; red flash f311; bokeh bloom f652-670 |
| J | **Transitions that are shapes** | silhouette, iris x2, push-ups, scale-through, page peel/curl (see the mechanics document) |
| K | **Surface texture overlays** | screen-fixed dot mesh on nearly every frame (amp ~7.5 % of brightness, pitch 3.65 px at 720 wide, -13.7 degrees), lifted tinted blacks, specks |

## How each is built in our pipeline
- A: Veo image-to-video from our stills (with explicit direction prompts), then grade and texture.
- B, C, D, H: code overlays (neon type with glow, cards, connector lines, halo ring, word captions); tracked to the clip where they follow a subject.
- E, F: screen replacement: HTML/CSS interface, four-corner perspective warp onto a blank-screen plate, glass reflections and sheen.
- G: a document image moved with a virtual camera (scroll, zoom, blur, rack focus) plus a drawn highlight and circle.
- I: bloom and flash layers.
- K: `va/texture.py` (`apply_v3`, presets `ref_match`, `print`, `newsprint`).

## Container and content (images that are part of a larger image)
The reference repeatedly uses a *container* (monitor, TV, card, document, window) that holds a *content* picture which later grows to fill the frame (picture coming out of picture). We plan these as pairs: a container plate with a blank, flat screen/paper, and a separate content image that we warp into it and then dive into.
