"""Timeline for the v3 script (compulsion beats): reads inputs/dance/voice3/words.json, writes remotion-app/public/dance/K4.json, words4.json, targets4.json."""
import json, re, cv2
W = json.load(open("inputs/dance/voice3/words.json")); norm = lambda s: re.sub(r"[^a-z']", "", s.lower())
def f(tok, n=0): return [w for w in W if norm(w[0]) == tok][n]
def seq(*t):
    i = next(i for i in range(len(W)) if all(i + k < len(W) and norm(W[i + k][0]) == x for k, x in enumerate(t))); return W[i][1], W[i + len(t) - 1][2]
K = dict(july=f("july")[1], fifteen=f("fifteen")[1], eighteen_end=f("eighteen")[2], strasbourg=f("strasbourg")[1], strasbourg_end=f("strasbourg")[2], woman=f("woman")[1],
 troffea=f("frau")[1], troffea_end=f("troffea")[2], could=f("could")[1], stop=f("stop")[1], stop_end=f("stop")[2], within=f("within")[1], thirty=f("thirty")[1], joined=f("joined")[1], her_end=f("her", 1)[2],
 weeks=f("weeks")[1], hundreds=f("hundreds")[1], hundreds_end=f("hundreds")[2], taken=f("taken")[1], hold=f("hold")[1], bodies=f("bodies")[1], bodies_end=f("bodies")[2],
 chroniclers=f("chroniclers")[1], feet=f("feet")[1], bled=f("bled")[1], bled_end=f("bled")[2], begged=f("begged")[1], end_end=f("end")[2],
 doctors=f("doctors")[1], doctors_end=f("doctors")[2], prescribed=f("prescribed")[1], dancing=f("dancing")[1], dancing_end=f("dancing")[2], council=f("council")[1], hired=f("hired")[1], musicians=f("musicians")[1], musicians_end=f("musicians")[2],
 but=f("but")[1], worse=f("worse")[1], worse_end=f("worse")[2], soon=f("soon")[1], banned=f("banned")[1], banned_end=f("banned")[2], dancers=f("dancers")[1], taken2=f("taken")[1], shrine=f("shrine")[1], shrine_end=f("shrine")[2],
 red=f("red")[1], shoes=f("shoes")[1], shoes_end=f("shoes")[2], september=f("september")[1], over=f("over")[1], over_end=f("over")[2], accounts=f("accounts")[1], died=f("died")[1], died_end=f("died")[2],
 what=f("what")[1], it_q_end=[w for w in W if norm(w[0]) == "it" and w[0].endswith("?")][0][2], theory=f("theory")[1], fear=f("fear")[1], famine=f("famine")[1], stress=f("stress")[1], spread=f("spread")[1], sickness=f("sickness")[1], sickness_end=f("sickness")[2],
 nobody=f("nobody")[1], sure_end=f("sure")[2], voice_end=W[-1][2])
K = {k: round(float(v), 2) for k, v in K.items()}; json.dump(K, open("remotion-app/public/dance/K4.json", "w"), indent=1); json.dump(W, open("remotion-app/public/dance/words4.json", "w")); print(K)
