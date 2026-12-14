# 7. Troubleshooting

| Error / symptom | Cause | Fix |
|---|---|---|
| `ping` fails from WSL (`172.x` address) | WSL uses NAT | Use native Ubuntu |
| `ping` fails on Ubuntu | The adapter has no IP | `nmcli con up g1`. Check `ip -br addr` |
| `NO-CARRIER` | Cable / robot power | Reseat the cable, check the robot is on |
| `Failed to build 'cyclonedds'` + `python3.14` in the path | Installing in `(base)` | `conda activate g1` (Python 3.10) first |
| `CondaToSNonInteractiveError` | Conda Terms of Service | `conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main` (and `/pkgs/r`) |
| `EnvironmentNameNotFound: g1` | The environment was never created | Accept the ToS, then `conda create -n g1 python=3.10 -y` |
| `git: command not found` | git not installed | `sudo apt install git -y` |
| `No module named unitree_sdk2py` | The SDK is not on PyPI | Clone `unitree_sdk2_python`, then `pip install -e .` |
| `logging_mp has no attribute get_logger` | Different `logging_mp` package | `setup/apply_g1_deploy_changes.sh` |
| `RuntimeError: No device connected` (RealSense) | No camera on the laptop | `setup/apply_g1_deploy_changes.sh` |
| `cp: ... No such file or directory` | The file isn't downloaded, or the folder is missing | `ls ~/Downloads`. `mkdir -p ~/G1_deploy/records` |
| `[INIT] waiting lowstate…` forever | No data from the robot | Check the ping, the adapter name in the command, and the robot power |
| Arms don't move after `[HOLD] Move to default.` | Robot in debug mode (arm_sdk ignored) | Restart the robot, use normal mode |
| `[PLAY] start, mode=workspace` | The joint-mode edit is missing | `setup/apply_g1_deploy_changes.sh` |
| Robot jiggles when lifted | Unitree's balance controller reacting in the air | L2+B (damping) first |
| Runner: `No data from the robot in 5 s` | Network / interface | As for `waiting lowstate` |
| Runner: `[STOP] tilt ...` / `joint speed ...` | A safety check tripped | Review the video before retrying |
| Runner: `control loop running late` | The laptop is busy | Close other programs, plug in the charger |
| Simulator: `policy.onnx hash mismatch` | Wrong or modified file | Re-download and verify the release |
