import sys, importlib
sys.path.insert(0, "/home/claude/adv")
import gen
mod = importlib.import_module(sys.argv[1]); only = set(map(int, sys.argv[2].split(","))) if len(sys.argv) > 2 else None
gen.run(mod.C, mod.S, only); gen.done()
