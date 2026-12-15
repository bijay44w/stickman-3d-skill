from studio import *

use_3d_world(True, stickman_3d=False, pbr=True, outline=True)

# Set A: 3D Downtown + Supercar + 2D Nano Banana Driver
A = V(0, 0, 0)
set_downtown(A)
car = vehicle("supercar", at=A + V(-14, -2.0, 0.04), yaw=0, length=4.5, headlights=True)
car.drive_path(0.0, 5.0, [A + V(0, -2.0, 0.04), A + V(18, 1.5, 0.04)], drift=-12)
tire_smoke(car, 2.0, 4.2)

drv = char("driver", A + V(-2, -6.5, 0.14), face=1, expr="grin")
drv.walk(0.0, 4.5, A + V(4, -6.5, 0.14))
drv.hold_2d("prop_trophy", side="r", size=0.42)

heli = aircraft("helicopter", at=A + V(-8, 10, 11), length=8.0)
heli.fly_path(0.0, 5.0, [A + V(8, 8, 10), A + V(22, 4, 12)])

# Set B: 3D Airport + Airliner + 2D Nano Banana Pilot running with 2D Briefcase prop
B = V(1000, 0, 0)
set_airport(B)
jet = aircraft("airliner", at=B + V(6, 0, 0.2), yaw=0, length=12.5)
pilot = char("pilot", B + V(-10, -7, 0.02), face=1, expr="determined")
pilot.hold_2d("prop_briefcase", side="r", size=0.40)
pilot.run(4.5, T.dur, B + V(2, -5, 0.02))

Cam(0.0, 4.5, drv, size="full", height="eye", yaw=160, dist=3.2, look="sunny", into="cut", name="downtown_2d").follow(drv, lag=0.15).arc(14)
Cam(4.5, T.dur, pilot, size="full", height="chest", yaw=-20, dist=2.8, look="golden_hour", into="cut", name="airport_2d_pilot").follow(pilot, lag=0.15).push(0.25)
