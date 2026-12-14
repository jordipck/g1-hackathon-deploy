# 6. Street 3302 on hardware (staged)

> **Approval required.** The Street 3302 release was marked *simulation only, hardware pending* by its authors. Only run this with the policy author's approval, the robot owner's OK, and staff on the hoist.

`scripts/street_hw_runner.py` runs the policy at 40 Hz over `rt/lowcmd` in **debug mode**, with safety checks. Any of these switch every joint to damping (kp 0, kd 8):

- Select on the remote, or Ctrl+C
- pelvis tilt over 50°
- any joint faster than 25 rad/s
- a policy action that is not finite or bigger than 10
- the control loop falling behind (laptop too busy)

## Simulation findings (read first)

| Condition | Result in simulation |
|---|---|
| Feet on the floor, gain 1.0 | ✅ Completes the dance |
| Feet on the floor, gain 0.5 | ❌ Falls in 0.7 s |
| Hanging in the air | ❌ Legs swing violently (> 25 rad/s) |

So: test the **pose** while hanging, but run the **dance** only with the feet on the floor at gain 1.0 and the hoist attached. The runner enforces gain 1.0 for `dance`.

## Stage 1: dry run (sends nothing)

Any robot mode. The robot can hang.

```bash
python ~/g1-hackathon-deploy/scripts/street_hw_runner.py dry --package ~/street-3302 --iface enx9c53223fc307
```

✅ `tilt=` about 1–5° while hanging, `|act|max` below about 5.5, time counting 0 → 22.4 s. Ctrl+C after 20 s.

## Prepare debug mode

1. Robot hanging, feet 10 cm+ off the floor. If it's in normal standing mode, press **L2+B** first (it goes soft).
2. Press **L2+R2** (both back triggers). The robot hangs **limp**. Check: an arm lifts freely by hand.
3. Run the dry stage again for 10 s: the tilt stays steady.

## Stage 2: pose (hanging, gain 0.5)

```bash
python ~/g1-hackathon-deploy/scripts/street_hw_runner.py pose --package ~/street-3302 --iface enx9c53223fc307 --gain 0.5
```

Type `GO`. Over 6 s, all joints move to the start pose (knees slightly bent, elbows about 50°, left and right mirrored), then `[HOLD] holding`. Press **Select** → `damping sent`.

Stop at once if any joint moves the wrong way or anything shakes.

## Stage 3: dance (feet on the floor, gain 1.0)

```bash
python ~/g1-hackathon-deploy/scripts/street_hw_runner.py dance --package ~/street-3302 --iface enx9c53223fc307 --gain 1.0 --seconds 3
```

1. Type `GO`. It ramps to the pose in the air (6 s).
2. `[READY] press START ...` → the hoist operator **lowers the robot until both feet are flat** and it stands, keeping the strap **about 5 cm slack**.
3. Press **START** on the remote (centre of the front, next to Select).
4. It dances, holds 2 s, then goes soft. The hoist catches it. Raise it again.

Then repeat with `--seconds 8`, then `--seconds 22.4`.

## Known result (14 Dec 2026)

The full 22.4 s dance completed on the real G1 with the hoist attached. The straps looked tight during deep crouches, so the hoist likely carried some weight. **It is not yet known to balance alone. Keep the hoist on.** Fixing this needs sim-to-real tuning of the policy (randomised motor strength, latency, mass, friction and sensor noise).

## Leave debug mode

Raise the robot and have staff restart it.
