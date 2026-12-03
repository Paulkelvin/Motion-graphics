"""Build the shared timeline (seconds) for the Dancing Plague reel from the real narration word times. Writes remotion-app/public/dance/K.json and words.json (used by the picture AND the sound)."""
import json, re, shutil, numpy as np, cv2
W = json.load(open("inputs/dance/voice2/words.json"))
norm = lambda s: re.sub(r"[^a-z']", "", s.lower())
def find(tok, nth=0):
    hits = [w for w in W if norm(w[0]) == tok]; return hits[nth]
def seq(*toks):                       # start of the first token, end of the last, for consecutive tokens
    i = next(i for i in range(len(W)) if all(i + k < len(W) and norm(W[i + k][0]) == t for k, t in enumerate(toks))); return W[i][1], W[i + len(toks) - 1][2]
K = dict(
    july=find("july")[1], fifteen=find("fifteen")[1], eighteen_end=find("eighteen")[2],
    strasbourg=find("strasbourg")[1], strasbourg_end=find("strasbourg")[2],
    woman=find("woman")[1], dance=find("dance")[1], dance_end=find("dance")[2],
    no_music=seq("no", "music")[0], no_reason_end=seq("no", "reason")[1],
    troffea=find("frau")[1], troffea_end=find("troffea")[2], stop=find("stop")[1], stop_end=find("stop")[2],
    thirty=find("thirty")[1], thirty_end=find("thirty")[2], hundreds=find("hundreds")[1], hundreds_end=find("hundreds")[2],
    doctors=find("doctors")[1], doctors_end=find("doctors")[2], cure=find("cure")[1], dance_it_out=seq("dance", "it", "out")[0], dance_it_out_end=seq("dance", "it", "out")[1],
    council=find("council")[1], guildhalls=find("guildhalls")[1], guildhalls_end=find("guildhalls")[2], musicians=find("musicians")[1], musicians_end=find("musicians")[2],
    but=find("but")[1], made=find("made")[1], worse=find("worse")[1], worse_end=find("worse")[2],
    soon=find("soon")[1], banned=find("banned")[1], banned_end=find("banned")[2], dancers=find("dancers")[1], shrine=find("shrine")[1], red=find("red")[1], shoes_end=find("shoes")[2],
    september=find("september")[1], over=find("over")[1], over_end=find("over")[2], died=find("died")[1], died_end=find("died")[2], records=find("records")[1], confirm_end=find("confirm")[2],
    what=find("what")[1], it_q_end=find("it")[2] if False else W[[i for i,w in enumerate(W) if norm(w[0])=="it" and w[0].endswith("?")][0]][2],
    theory=find("theory")[1], fear=find("fear")[1], famine=find("famine")[1], stress=find("stress")[1], spread=find("spread")[1], sickness=find("sickness")[1], sickness_end=find("sickness")[2],
    nobody=find("nobody")[1], sure_end=find("sure")[2], voice_end=W[-1][2])
K = {k: round(float(v), 2) for k, v in K.items()}
json.dump(K, open("remotion-app/public/dance/K.json", "w"), indent=1); json.dump(W, open("remotion-app/public/dance/words.json", "w"))
print(json.dumps(K))
# depth at the arrow targets (plate pixel coordinates)
def depth(plate, x, y):
    d = cv2.imread(f"remotion-app/public/dance/depth/{plate}.png", 0); h, w = d.shape; return round(float(d[min(h - 1, int(y)), min(w - 1, int(x))]) / 255, 3)
T = dict(p2_head=(443, 720, depth("P2", 443, 720)), p4_left=(179, 755, depth("P4", 179, 755)), p4_right=(568, 806, depth("P4", 568, 806)), p6_fiddler=(157, 812, depth("P6", 157, 812)))
print(T)
json.dump(T, open("remotion-app/public/dance/targets.json", "w"))
