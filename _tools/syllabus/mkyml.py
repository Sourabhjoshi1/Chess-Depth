import yaml, curricula
data = curricula.load(); out = {}
for c in curricula.COURSES:
    parts, s = data[c["key"]]; P = []
    for a, focus, rng in parts:
        letter, name = a.split(": ", 1); lo, hi = rng.split("-")
        P.append(dict(name=name, letter=letter, focus=focus, range=f"Sessions {lo} to {hi}",
                      sessions=[dict(n=i + 1, title=x[1], learn=x[2]) for i, x in enumerate(s) if x[0] == a]))
    out[c["name"]] = dict(sessions=len(s), goal=c["goal"], parts=P)
hdr = "# Session-by-session plans for each level, shown on /curriculum/. Generated from _tools/syllabus/curricula.py\n# (Beginner I and II come from their curriculum workbooks). Keys match the sublevel names in _data/levels.yml.\n"
new = hdr + yaml.safe_dump(out, sort_keys=False, allow_unicode=True, width=1000)
old = open("/home/claude/site/repo/_data/syllabus.yml").read()
o = yaml.safe_load(old); n = yaml.safe_load(new)
for k in o: print(k, o[k] == n[k])
open("/home/claude/site/repo/_data/syllabus.yml", "w").write(new); print(list(n))
