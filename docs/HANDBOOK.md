# G1 deployment handbook: what we did on 14 December 2026

Robot: Unitree G1 EDU, 23-DoF, at the hackathon venue (Systronics), hanging from a gantry hoist.
Laptop: Lenovo IdeaPad Slim 3, Ubuntu 26.04 (dual boot), user `phurich`.

## 1. Results of the day

| # | What | Mode | Result |
|---|---|---|---|
| 1 | ReversedWrists, arms only, half speed and full speed | Normal mode (Unitree balances the legs) | ✅ Ran on the real robot |
| 2 | Street 3302 full-body dance in MuJoCo simulation | Laptop only | ✅ Finishes 22.4 s upright |
| 3 | Street 3302 stage 1: dry run (read sensors only) | Any mode | ✅ Tilt about 1°, actions up to 5.0 (simulation peak 5.2) |
| 4 | Street 3302 stage 2: pose test, hanging, gain 0.5 | Debug mode | ✅ Smooth, symmetric, Select stop works |
| 5 | Street 3302 stage 3: full dance, feet on the floor, gain 1.0, hoist attached | Debug mode | ✅ Whole body danced to the end. ⚠️ Straps looked tight in deep crouches, so it is likely the hoist carried some weight |
| 6 | Street 3302 arm moves for normal mode (`street3302_arms*.npz`) | Normal mode | Made and checked in simulation, not yet run on the robot |

Hardware-run note: Street 3302 was released as simulation-only (hardware status pending the 15 December handover). It was run on hardware on 14 December under approval from its author (team senior), with Systronics staff and the hoist.

## 2. Network and hardware

- Robot network 192.168.123.0/24 has no DHCP. The laptop is set to a fixed IP, 192.168.123.222/24.
- 192.168.123.161 is the locomotion computer (ping target). 192.168.123.164 is the Jetson (`ssh unitree@192.168.123.164`, not needed today).
- USB-Ethernet adapter name: `enx9c53223fc307`.
- One-time setup: `sudo nmcli con add type ethernet ifname enx9c53223fc307 con-name g1 ipv4.method manual ipv4.addresses 192.168.123.222/24 ipv6.method disabled`
- Each time: `nmcli con up g1`, then `ping -c 2 192.168.123.161`.

## 3. Laptop software

Run `setup/setup_laptop.sh` (or the same steps by hand):

1. Miniconda, then `conda init`. Reopen the Terminal.
2. Accept the conda Terms of Service for `pkgs/main` and `pkgs/r` (otherwise `conda create` fails).
3. `conda create -n g1 python=3.10` → `conda activate g1`. Python 3.14 (the base environment) cannot build `cyclonedds 0.10.2`.
4. `conda install -c conda-forge pinocchio casadi`, then pip install the rest.
5. `unitree_sdk2_python` from GitHub with `pip install -e .`. It is not on PyPI.
6. Clone G1_deploy, then run `setup/apply_g1_deploy_changes.sh`.

Changes we made to G1_deploy (all in `apply_g1_deploy_changes.sh`):

| File | Change | Why |
|---|---|---|
| `g1_high_level_controller.py` line 690 | `mode="workspace"` → `mode="joint"` | Replay exact joint angles |
| `g1_arm_IK.py` lines 10–11 | `logging_mp.get_logger` → `logging.getLogger` | pip's `logging_mp` has no `get_logger` |
| `g1_high_level_controller.py` line 121 | `VisionQRDetector(...)` → `None` | No RealSense camera on the laptop |
| `records/traj_*` | Moved to `records_demo_backup/` | L1/L2 would auto-play the authors' demo motions |

## 4. Robot modes

| Mode | How | Legs | Arms | Stops |
|---|---|---|---|---|
| Normal | Staff's usual start | Unitree balances | Arm program (`rt/arm_sdk`) | L2+B, Select, Ctrl+C |
| Debug | L2+R2 while hanging and limp | Our program (`rt/lowcmd`) | Our program | Select, Ctrl+C, battery button. L2+B does NOT work |
| Leave debug mode | Restart the robot while hanging | | | |

## 5. How to run each thing

Always start with: `cd ~/G1_deploy && conda activate g1`, then the ping.

**A. Arm motions (normal mode):** ReversedWrists or Street arms

```
python deploy_real/g1_high_level_controller.py enx9c53223fc307
```

Press Enter. The arms go limp for about 1 s, then move to the default pose. Type a motion name and press Enter, e.g. `street3302_arms_half_speed`. On the remote, tap ↑ (move to the start pose), then tap ↓ (play). Select ends the program. Tap the buttons, do not hold them. Don't press Y (arms limp) or A (record).

**B. Street 3302 simulation (laptop only)**

```
python scripts/street_sim_viewer.py --package ~/street-3302 --repo ~/G1_deploy
```

SPACE is a practice e-stop. R restarts.

**C. Street 3302 on hardware (debug mode, author approval and staff required)**

```
# stage 1: read only, sends nothing
python scripts/street_hw_runner.py dry   --package ~/street-3302 --iface enx9c53223fc307
# stage 2: hanging, feet 10 cm+ off the floor, type GO
python scripts/street_hw_runner.py pose  --package ~/street-3302 --iface enx9c53223fc307 --gain 0.5
# stage 3: type GO, wait for [READY], lower the feet flat on the floor (hoist about 5 cm slack), press START
python scripts/street_hw_runner.py dance --package ~/street-3302 --iface enx9c53223fc307 --gain 1.0 --seconds 3
```

Then repeat stage 3 with `--seconds 8`, then `--seconds 22.4`.

The runner switches every joint to damping when: Select or Ctrl+C is pressed, tilt goes over 50°, any joint moves faster than 25 rad/s, an action is not finite or over 10, or the 40 Hz loop falls behind.

## 6. Safety rules we used

- Hoist attached for every run. Everyone at least 1.5 m away (2 m when the legs move). One person on the remote with a thumb on Select.
- Anyone says STOP → Select + Ctrl+C (+ L2+B in normal mode). Last resort: the battery button.
- Release first: full-body ReversedWrists playback falls in simulation, so it is arms only.
- In simulation, Street 3302 falls at gain 0.5 on the floor, and swings the legs violently in the air. So the dance stage requires gain 1.0 with the feet on the floor.
- Rest the motors 5–10 minutes between full dances.

## 7. Lessons learned and errors we hit

| Problem | Fix |
|---|---|
| WSL can't reach 192.168.123.x (NAT) | Use native Ubuntu |
| Ping failed, adapter had no IP | `nmcli` connection with a fixed IP |
| `cyclonedds` build error (Python 3.14) | Work inside the `g1` environment (Python 3.10) |
| `CondaToSNonInteractiveError` | `conda tos accept ...` for main and r |
| `git: command not found` | `sudo apt install git` |
| `logging_mp ... get_logger` | Use Python's logging (section 3) |
| `RuntimeError: No device connected` (RealSense) | `self.vision = None` |
| Robot jiggles when lifted in normal mode | L2+B (damping) first, then L2+R2 |

## 8. Open items

1. **Balance without the hoist:** the full policy likely needs sim-to-real tuning (randomised motor strength, delay, mass, friction and sensor noise; matching the real motors). Next step: add logging to the runner, do one hoisted run, compare it with simulation, and give the data to the policy author.
2. **Normal-mode show:** run `street3302_arms_half_speed`, then full speed, with Unitree balancing the legs.
3. **Optional:** Unitree `LocoClient` leg moves (stand height, small steps, turning) timed with the Street arm moves.
4. **Handover (15 Dec):** confirm the official runner, the hardware gains and limits, and eligibility of the hardware run.

## 9. Files

| File | What |
|---|---|
| `scripts/street_sim_viewer.py` | Full-body Street 3302 in MuJoCo, simulation only, checks the policy hash |
| `scripts/street_hw_runner.py` | Staged hardware runner: dry / pose / dance |
| `scripts/convert_motion_to_arm_record.py` | 23-DoF motion → arm-controller record (50 Hz, joint limits, 4 s ease-out) |
| `records/reversed_wrists_arms*.npz` | ReversedWrists arms, full speed (30 s) and half speed (56 s) |
| `records/street3302_arms*.npz` | Street 3302 arm moves from simulation, full speed (26 s) and half speed (49 s) |
| `setup/*.sh` | Laptop setup and G1_deploy fixes |

Not in this repo on purpose: `policy.onnx`, `interface.json`, the Street zip and its videos. These stay within the authorized review group. Put the package in `~/street-3302` on the laptop.
