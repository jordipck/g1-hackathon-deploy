# Arm motion files

Format: G1_deploy arm-controller record (`traj` N×26 at 50 Hz: `q(12) | pL(3) | qL(4 xyzw) | pR(3) | qR(4 xyzw)`, plus `dt` and `note`).
Joint order = `config_high_level.yaml` `action_joints`: motors 15–19, 21 (left arm), 22–26, 28 (right arm). Wrist yaw is 0 (the 23-DoF G1 has no wrist pitch or yaw).

| File | Source | Length | Notes |
|---|---|---|---|
| `reversed_wrists_arms_half_speed.npz` | ReversedWrists 23-DoF reference motion | 56 s | Play first |
| `reversed_wrists_arms.npz` | same | 30 s | Right wrist roll clamped −110° → −108° |
| `street3302_arms_half_speed.npz` | Arm joints recorded from the Street 3302 policy in MuJoCo | 49 s | Play first. Hands cross at about 10 s (≈5 cm gap) |
| `street3302_arms.npz` | same | 26 s | |

All files: 5° margin inside the URDF joint limits, a 4 s ease back to the controller default pose, made with `scripts/convert_motion_to_arm_record.py`.

Copy into G1_deploy: `cp records/*.npz ~/G1_deploy/records/` (done by `setup/apply_g1_deploy_changes.sh`).
