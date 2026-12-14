# 4. Arm motions in normal mode

Unitree's controller balances the legs. Our program (G1_deploy's arm controller) moves the arms through `rt/arm_sdk`. This is the safest way to show motion.

Available motions (in `~/G1_deploy/records/`, see [records/README.md](../../records/README.md)):

| Name | Length |
|---|---|
| `reversed_wrists_arms_half_speed` | 56 s |
| `reversed_wrists_arms` | 30 s |
| `street3302_arms_half_speed` | 49 s |
| `street3302_arms` | 26 s |

**Always play the half-speed version first.**

## Steps

1. Robot hanging. Staff put it in **normal standing mode** (**not** debug mode, not L2+R2).
2. Laptop:
   ```bash
   cd ~/G1_deploy && conda activate g1
   bash ~/g1-hackathon-deploy/setup/check.sh enx9c53223fc307
   python deploy_real/g1_high_level_controller.py enx9c53223fc307
   ```
3. `Ensure no obstacle. Press ENTER...`: check the area, then press Enter.
   The arms go **limp for about 1 s**, then move to the default pose over 3 s. You'll see `[HOLD] Move to default.`
4. Type the motion name in the same Terminal and press Enter, e.g.:
   ```
   street3302_arms_half_speed
   ```
   ✅ `[CMD] selected #3 street3302_arms_half_speed`
5. Remote: **tap ↑** → the arms move to the start pose (`[REPLAY] Transition complete`).
6. Remote: **tap ↓** → it plays. Check that it says `mode=joint`.
7. `[PLAY] Finished.` → you can select another motion (step 4), or press **Select** to exit.

## Expected output (normal)

```
[DDS] Arm Publisher & Subscriber ready.
[MOTION BANK] loaded: reversed_wrists_arms, reversed_wrists_arms_half_speed, street3302_arms, street3302_arms_half_speed
[INIT] control thread started.
[HL] Ender zero torque mode.
[HL] Enter damping mode.
[HOLD] Move to default.
```

The `RuntimeWarning ... pinocchio` and `[INFO] 切换到手势 DEFAULT` (the Dex3 hand, not fitted) lines are harmless.

## Legs

In normal mode the legs only balance. Staff can make the robot step in place with the **joysticks** (sticks only; our program uses the buttons).

## Make your own arm motion

From any 23-DoF motion `.npz` (`angles_rad`, `actuator_names`, `fps`):
```bash
cd ~/G1_deploy
python ~/g1-hackathon-deploy/scripts/convert_motion_to_arm_record.py my_motion.npz records/my_motion_arms.npz --speed 0.5
```
It keeps the arms only, stays 5° inside the joint limits, resamples to 50 Hz and adds a 4 s ease back to the default pose.
