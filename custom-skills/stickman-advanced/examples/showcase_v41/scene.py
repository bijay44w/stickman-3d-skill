from studio import *

use_3d_world(True, stickman_3d=True, pbr=True, outline=True)

# Set A: One-line Downtown + Supercar (transparent windshield with Stickman3D driver inside!) + Helicopter
A = V(0, 0, 0)
set_downtown(A)
car = vehicle("supercar", at=A + V(-14, -2.0, 0.04), yaw=0, length=4.5, headlights=True)
car.drive_path(0.0, 5.0, [A + V(0, -2.0, 0.04), A + V(18, 1.5, 0.04)], drift=-12)
tire_smoke(car, 2.0, 4.2)

drv = char("driver", A + V(0, 0, 0), face=1, scale=0.65, expr="grin")
drv.ride(car, 0.0, 5.0, seat=(0.1, 0.0, -0.02), visible=True)

heli = aircraft("helicopter", at=A + V(-8, 10, 11), length=8.0)
heli.fly_path(0.0, 5.0, [A + V(8, 8, 10), A + V(22, 4, 12)])
sfx("tire_screech", 1.8, 3.2)
sfx("helicopter", 0.0, 4.0)

# Set B: One-line Airport + Airliner + 2-joint running Stickman holding 3D briefcase
B = V(1000, 0, 0)
set_airport(B)
jet = aircraft("airliner", at=B + V(6, 0, 0.2), yaw=0, length=12.5)
pilot = char("pilot", B + V(-10, -7, 0.02), face=1, expr="determined")
pilot.hold_3d("briefcase", side="r")
pilot.run(4.5, T.dur, B + V(2, -5, 0.02))
sfx("jet_flyby", 5.0, 7.2)

Cam(0.0, 4.5, car, size="wide", height="eye", yaw=-35, dist=6.5, look="sunny", into="cut", name="supercar_heli").follow(car, lag=0.15).arc(14)
Cam(4.5, T.dur, pilot, size="full", height="chest", yaw=-20, dist=2.8, look="golden_hour", into="cut", name="airport_pilot").follow(pilot, lag=0.15).push(0.25)
