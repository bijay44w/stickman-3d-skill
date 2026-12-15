"""Worked v4 3D Stickman + 3D Cars + Modern 3D City example scene (`examples/chase_3d/scene.py`)."""
from studio import *

# 1. Switch on the v4 3D Stickman & detailed 3D World pipeline
use_3d_world(True, stickman_3d=True, pbr=True, outline=True)

def W(line_i, word, n=1):
    """Exact start second of `word` inside script line `line_i`."""
    t0, t1 = T.line(line_i)
    k = "".join(c for c in word.lower() if c.isalnum())
    hits = [w["s"] for w in T.words_in(t0 - 0.02, t1 + 0.05) if "".join(c for c in w["w"].lower() if c.isalnum()) == k]
    return hits[min(len(hits), n) - 1] if hits else t0

# ------------------------------------------------------------------ Set A: Downtown Modern 3D City Avenue (origin)
A = V(0, 0, 0)
terrain(A, size=(240, 240), color="#4e7a3a", kind="grass", hills=0.25, seed=3)
mountains(A, n=16, dist=(130, 190), h=(18, 42), color="#6e8098", seed=5)
clouds(A, n=14, radius=110, height=(28, 48), seed=4)
skyline(A, n=34, dist=(85, 135), color="#7f8fa6", spire=0.15, seed=9)

# Main 4-lane avenue along X (-75..+75, road y=-5.5..+5.5, sidewalks y=-8.5..-5.5 & +5.5..+8.5)
asphalt_road(A + V(-75, 0, 0), A + V(75, 0, 0), w=11.0, lanes=4, sidewalk=3.0, streetlights=True, gap=16.0)
asphalt_road(A + V(0, -55, 0), A + V(0, 55, 0), w=8.5, lanes=2, sidewalk=2.5, streetlights=False)
crosswalk(A + V(-8.5, 0, 0), rot=0, w=10.2, length=3.0)
crosswalk(A + V(8.5, 0, 0), rot=0, w=10.2, length=3.0)

# Modern 3D skyscrapers & shops set back cleanly behind the sidewalks (y = +-16.5) so sidewalk cameras never clip walls
city_block(A + V(-55, 16.5, 0), n=8, facing=-90, spacing=1.6, kind="commercial", height_range=(13, 28), seed=11)
city_block(A + V(55, -16.5, 0), n=8, facing=90, spacing=1.6, kind="commercial", height_range=(13, 26), seed=22)

for tx in (-28, -15, 15, 28, 42):
    for sy in (-7.6, 7.6):
        tree(A + V(tx, sy, 0.14), kind="round", h=4.6, seed=abs(tx * 3 + int(sy)))
        bench(A + V(tx + 3.4, sy * 1.02, 0.14), rot=0 if sy > 0 else 180)

for cx, cy, rt in ((-7.2, 6.8, -90), (7.2, -6.8, 90), (-7.2, -6.8, 0), (7.2, 6.8, 180)):
    kit_model("city-kit-roads/traffic-light", A + V(cx, cy, 0.14), rot=rt, height=4.4)
    kit_model("car-kit/cone", A + V(cx * 0.85, cy * 0.78, 0.05), height=0.65)

# Parked background 3D vehicles for street depth
vehicle("suv", at=A + V(-26, -4.1, 0.04), yaw=0, length=4.4)
vehicle("delivery", at=A + V(28, 4.2, 0.04), yaw=180, length=5.4)
vehicle("hatchback-sports", at=A + V(38, -4.1, 0.04), yaw=0, length=4.0, color="#2ecc71")

# ------------------------------------------------------------------ Hero 3D Cars & 3D Stickmen
t_end = T.dur
t_quote0, t_quote1 = T.line(1)

# Yellow taxi driving backward down the avenue!
taxi = vehicle("taxi", at=A + V(-22, 2.1, 0.04), yaw=180, length=4.3, headlights=True)
taxi.drive_path(0.0, t_end, [
    A + V(-8, 2.1, 0.04),
    A + V(4, 1.8, 0.04),
    A + V(16, -1.6, 0.04),
    A + V(34, -2.1, 0.04),
], kind="linear", drift=-18.0)

# Police cruiser chasing with flashing red/blue 3D lightbar!
cop_car = vehicle("police", at=A + V(-31, 2.3, 0.04), yaw=0, length=4.4, headlights=True, siren=True)
cop_car.drive_path(0.0, t_end, [
    A + V(-16, 2.2, 0.04),
    A + V(-3, 2.0, 0.04),
    A + V(8, -1.2, 0.04),
    A + V(24, -2.0, 0.04),
], kind="linear")

# 3D Stickman hero cabbie on the south sidewalk (camera stands on the street side looking toward him + buildings behind, or looking toward street)
cabbie = char("cabbie", A + V(-3.2, -6.5, 0.14), face=1, expr="shocked")
cabbie.walk(0.0, W(2, "gearbox"), A + V(1.4, -6.4, 0.14))
cabbie.expr(W(2, "jammed"), "worried").gesture(W(2, "jammed"), W(3, "Every"), "facepalm")
cabbie.gag(W(2, "jammed"), W(2, "intersection") + 0.4, "sweat")
cabbie.expr(W(3, "whipped"), "grin").gesture(W(3, "whipped"), t_end, "fist")

# 3D Stickman police officer shouting the quoted line on the sidewalk
officer = char("officer", A + V(-11.0, -6.3, 0.14), face=1, expr="angry")
officer.say(t_quote0, t_quote1).gesture(t_quote0 - 0.1, t_quote1 + 0.3, "point")
officer.gag(t_quote0, t_quote1 + 0.2, "steam")
officer.run(t_quote1 + 0.1, t_end, A + V(6.0, -6.3, 0.14), face=1)

# 3D Stickman shopkeeper & reactive 3D crowd on the sidewalks
shop = char("shopkeeper", A + V(9.5, -6.4, 0.14), face=-1, expr="neutral")
shop.expr(W(3, "lunged"), "shocked").gesture(W(4, "pointed") - 0.3, t_end, "point")
shop.gag(W(4, "pointed"), t_end, "exclaim")

spots = crowd_spots(A + V(4.0, 6.8, 0.14), 10, spread=(18.0, 0.8), seed=8, min_gap=1.5)
for i, sp in enumerate(spots):
    p = char(f"crowd_{i + 1:02d}", sp, face=-1 if i % 2 else 1, expr="neutral")
    p.expr(W(2, "intersection") + (i % 3) * 0.2, "shocked" if i % 2 == 0 else "grin")
    if i % 2 == 0:
        p.gesture(W(4, "Shoppers") + (i % 4) * 0.15, t_end, "point" if i % 4 == 0 else "wave")

# ------------------------------------------------------------------ Shots (moving film camera, zero gaps 0 .. T.dur)
s1_end = t_quote0
s2_end = W(2, "You")
s3_end = W(3, "Every")
s4_end = W(4, "Shoppers")

# Shot 1 (Hook): Wide action chase shot (dist=9.5 -> push to ~6.5) framing BOTH the yellow taxi & chasing police cruiser + skyscrapers
c1 = Cam(0.0, s1_end, taxi, size="wide", height="eye", yaw=-42, dist=9.5, pitch=11, look="sunny", into="cut", name="hook")
c1.follow(taxi, lag=0.15).push(0.45, dur=1.2).arc(18)

# Shot 2 (Quote): Medium close-up on the 3D Police Stickman yelling "Pull over right now!" (yaw=165 stands on sidewalk looking north across the avenue)
c2 = Cam(s1_end, s2_end, officer, size="mcu", height="chest", yaw=20, dist=1.65, look="sunny", into="cut", name="officer_yell")
c2.push(0.28).orbit(-12)

# Shot 3 (Setup): 3D Cabbie Stickman on the curb grabbing his head in panic as traffic & skyscrapers fill the background (yaw=-18 stands south of him looking north across the road!)
c3 = Cam(s2_end, s3_end, cabbie, size="full", height="chest", yaw=-18, dist=2.4, look="sunny", into="dissolve", name="cabbie_panic")
c3.follow(cabbie, lag=0.2).push(0.25).arc(14)

# Shot 4 (Chase turn): High crane chase angle watching the yellow taxi whip past the patrol car at the intersection
c4 = Cam(s3_end, s4_end, cop_car, size="wide", height="high", yaw=-52, dist=7.6, pitch=24, look="golden_hour", into="cut", name="intersection_chase")
c4.follow(cop_car, lag=0.18).crane(-10, dur=2.2).arc(22)

# Shot 5 (Payoff): Sidewalk 3D stickman shopkeeper & crowd pointing across the avenue as both vehicles & sirens blast past skyscrapers (yaw=-24 looks north across the street!)
c5 = Cam(s4_end, t_end, shop, size="wide", height="chest", yaw=-24, dist=3.6, look="golden_hour", into="dissolve", name="crowd_payoff")
c5.pull(0.30).orbit(16)
