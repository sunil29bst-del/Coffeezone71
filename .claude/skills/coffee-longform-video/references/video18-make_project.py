import json, os, sys
os.environ["BA_VOICE"] = "/home/user/Coffeezone71/production/video18/voiceover"
sys.path.insert(0, "/home/user/Coffeezone71/.claude/skills/coffee-longform-video/scripts")
from barista_anims import at
p17 = json.load(open("../video17/project.json"))
st = "/home/user/Coffeezone71/production/video18/stock/"
ph = "/home/user/Coffeezone71/production/video14/photos/"
src = {k: p17["sources"][k] for k in ("APRON", "POURCUP", "TASTE2", "LATTE", "SUB", "P3")}
for k, f in dict(S_PARCH=17188173, S_NURSERY=34498136, S_BAGS=11256647, S_ROWS=8467929, S_RAINLEAF=27638494, S_DROPS=5062382,
                 S_SHADE=40560791, S_BUDS=33516242, S_FLOWER=33516243, S_GREEN=33516244, S_COLOURS=35034237, S_RIPE=30690821,
                 S_PICK=35048079, S_PICK2=7118139, S_BASKET=10692778).items():
    src[k] = f"{st}{f}.mp4"
src["N_BUCKET"] = ph + "BUCKET.jpg"
lt = lambda t, s, pos="bl": {"type": "lower_third", "title": t, "sub": s, "color": "amber", "pos": pos}
ov = {"t_name": p17["overlays"]["t_name"], "t_ep": lt("COFFEE KNOWLEDGE", "the coffee tree life cycle, seed to harvest", "top"),
      "l_next": p17["overlays"]["l_next"], "l_sub": p17["overlays"]["l_sub"],
      "l_seed": lt("EVERY BEAN IS A SEED", "coffee seed in its parchment skin"),
      "l_nursery": lt("NURSERY", "seedlings in small bags, under shade"),
      "l_plant": lt("PLANTING", "at the start of the rainy season"),
      "l_shade": lt("SHADE TREES", "protect young coffee from strong sun"),
      "l_flower3": lt("AFTER ABOUT 3 YEARS", "the tree is ready to flower"),
      "l_rain": lt("RAIN AFTER A DRY SPELL", "wakes up the flower buds"),
      "l_flower": lt("COFFEE FLOWER", "small · white · jasmine-like scent"),
      "l_green": lt("GREEN CHERRY", "grows where each flower was"),
      "l_colours": lt("GREEN → YELLOW → RED", "cherries ripen at different speeds"),
      "l_ripe": lt("RIPE CHERRY", "sweet fruit around the seeds"),
      "l_select": lt("SELECTIVE HAND PICKING", "only ripe red cherries · several passes"),
      "l_mixed": lt("MIXED RIPENESS", "ripe and unripe cherries together"),
      "l_proc": lt("AFTER PICKING", "the cherries go to processing"),
      "l_real": lt("A REAL BRANCH", "green and red cherries at the same time"),
      "l_turn": lt("YOUR TURN", "how long until a coffee tree's first harvest?")}
X = lambda n, o=0, l=1: [f"X_{n}", round(o, 2), l]
seg = [None] * 36
a0 = at(0, "Plant one"); seg[0] = {"clips": [["S_PARCH", 0, a0], X("t_hook", a0, 6)], "overlays": [["l_seed", 0.1, a0]]}
for i, n in ((1, "t_decades"), (2, "t_promise"), (4, "t_twoseeds"), (5, "t_peaberry"), (6, "t_whichseed"), (7, "t_fresh"), (8, "t_root"),
             (9, "t_soldier"), (10, "t_butterfly"), (15, "t_years"), (18, "t_pollen"), (20, "t_ripen"), (23, "t_harvests"), (27, "t_loop"),
             (28, "t_prune"), (29, "t_stump"), (30, "t_replant"), (33, "t_recap")):
    seg[i] = {"clips": [X(n, 0, 8)], "overlays": []}
seg[3] = {"clips": [["APRON", 0, 3.6], ["POURCUP", 1, 5.0]], "overlays": [["t_name", 0.3, None], ["t_ep", 0.3, None]]}
seg[11] = {"clips": [["S_NURSERY", 2, 3.0], ["S_BAGS", 0, 2.6]], "overlays": [["l_nursery", 0.2, None]]}
seg[12] = {"clips": [["S_ROWS", 0, 1.3], X("t_months", 1.3, 5)], "overlays": []}
seg[13] = {"clips": [["S_BAGS", 4, 2.6], ["S_RAINLEAF", 0, 2.6]], "overlays": [["l_plant", 0.2, None]]}
a = at(14, "In the wild"); seg[14] = {"clips": [["S_SHADE", 20, a], X("t_height", a, 7)], "overlays": [["l_shade", 0.2, a]]}
a = at(16, "Often a good rain"); b = at(16, "wakes up")
seg[16] = {"clips": [["S_BUDS", 0, a], ["S_DROPS", 0.2, b - a], ["S_BUDS", 3.5, 3.0]], "overlays": [["l_flower3", 0.1, a], ["l_rain", a, None]]}
a = at(17, "A whole hillside"); seg[17] = {"clips": [["S_FLOWER", 3, a], X("t_flowers", a, 5)], "overlays": [["l_flower", 0.1, a]]}
seg[19] = {"clips": [["S_GREEN", 0, 4]], "overlays": [["l_green", 0.2, None]]}
a = at(21, "Some varieties"); seg[21] = {"clips": [["S_COLOURS", 0, a], X("t_colours", a, 4)], "overlays": [["l_colours", 0.2, a]]}
a = at(22, "The thin"); seg[22] = {"clips": [["S_RIPE", 0, a], X("t_sweet", a, 4)], "overlays": [["l_ripe", 0.1, a]]}
seg[24] = {"clips": [["S_PICK", 2, 3.6], ["S_PICK2", 2, 3.6]], "overlays": [["l_select", 0.2, None]]}
a = at(25, "mixes"); seg[25] = {"clips": [X("t_strip", 0, a), ["S_BASKET", 0, 3]], "overlays": [["l_mixed", a, None]]}
a = at(26, "washed"); seg[26] = {"clips": [["N_BUCKET", 0, a], X("t_process", a, 5)], "overlays": [["l_proc", 0.1, a]]}
a = at(31, "at the same time"); seg[31] = {"clips": [X("t_branch", 0, a), ["S_SHADE", 0, 3]], "overlays": [["l_real", a, None]]}
seg[32] = {"clips": [X("t_unripe", 0, 5), ["TASTE2", 0, 1.6]], "overlays": []}
seg[34] = {"clips": [["TASTE2", 8, 5.3]], "overlays": [["l_turn", 0.3, None]]}
seg[35] = p17["segments"][34]
P = {"name": "CoffeeZone_Video18_Coffee_Tree_Life_Cycle", "out_dir": "out", "work_dir": "work", "voice_dir": "voiceover/lines",
     "captions": json.load(open("voiceover/lines.json")), "sources": src, "overlays": ov, "segments": seg,
     "section_ends": [2, 3, 7, 10, 14, 15, 18, 22, 26, 30, 32], "gap": 0.3, "section_gap": 0.9, "lead": 0.25,
     "music": "music.mp3", "music_volume": 0.16, "end_screen": {"source": "P3", "seconds": 20, "sub": "Coffee Zone · Coffee Knowledge"},
     "chapters": {"0": "Every bean is a seed", "3": "Intro", "4": "The seed & the peaberry", "8": "Germination: soldier & butterfly",
                  "11": "Nursery & planting", "15": "The first years", "16": "First flowers & pollination", "19": "Cherries & ripening",
                  "23": "Harvest", "27": "Pruning & stumping", "31": "One branch, every stage", "33": "Recap & your turn"}}
for f in sorted(os.listdir("anims")):
    if f.endswith(".mp4"): src["X_" + f[:-4]] = os.path.abspath("anims/" + f)
json.dump(P, open("project.json", "w"), indent=1, ensure_ascii=False)
