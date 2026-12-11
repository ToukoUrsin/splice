"""Studio B at 5:58 pm: plate 1 (5:12 pm light, ON AIR off) with the clock at two minutes to six (content/plates/booth-5.webp)."""
import sys; sys.path.insert(0, "art/scenes")
SRC = open("art/scenes/booth.py").read()
OLD = "vis(c1, [1]); vis(c2, [2, 3]); vis(c3, [4])"
assert OLD in SRC
SRC = SRC.replace(OLD, 'vis([c1, c2, c3], [])\nc4 = wall_clock("clock558", (-1.05, BY, 1.62), (math.pi / 2, 0, 0), 5, 58, r=0.2)\nvis(c4, [1, 2, 3, 4])')
exec(compile(SRC, "booth.py", "exec"))
