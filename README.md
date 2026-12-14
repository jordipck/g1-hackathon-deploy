# G1 Deploy Kit: Unitree G1 (23-DoF) from zero to dancing

A step-by-step kit to set up a laptop, connect to a **Unitree G1 23-DoF EDU**, and run:

- **arm motions** in normal mode (Unitree keeps the legs balanced), and
- the **Street 3302** full-body dance policy, in simulation and (with approval) on hardware.

Tested on 14 December 2026 at the hackathon venue: Lenovo IdeaPad Slim 3, Ubuntu 26.04, G1 hanging from a gantry hoist.

## Follow the guides in order

| # | Guide | Time | Robot needed? |
|---|---|---|---|
| 0 | [What you need](docs/guides/00-what-you-need.md) | 5 min | No |
| 1 | [Laptop setup (Ubuntu + Python)](docs/guides/01-laptop-setup.md) | 30 min | No |
| 2 | [Connect to the robot](docs/guides/02-connect-to-robot.md) | 10 min | Yes |
| 3 | [Safety and emergency stop](docs/guides/03-safety.md) | 10 min | Read before any robot run |
| 4 | [Arm motions in normal mode](docs/guides/04-arm-motions.md) | 15 min | Yes |
| 5 | [Street 3302 in simulation](docs/guides/05-street-simulation.md) | 10 min | No |
| 6 | [Street 3302 on hardware (staged)](docs/guides/06-street-hardware.md) | 30 min | Yes + approval |
| 7 | [Troubleshooting](docs/guides/07-troubleshooting.md) | As needed | |

Field notes from the first deployment: [docs/HANDBOOK.md](docs/HANDBOOK.md)

## Quick start (if you've done it before)

```bash
bash setup/setup_laptop.sh                        # once
bash setup/setup_network.sh enx9c53223fc307       # once per adapter (use your adapter name)
bash setup/check.sh                               # every session
cd ~/G1_deploy && conda activate g1
python deploy_real/g1_high_level_controller.py enx9c53223fc307
```

## Repository layout

```
README.md               you are here
docs/guides/            numbered step-by-step guides (start at 00)
docs/HANDBOOK.md        what we did on 14 Dec 2026, results, lessons learned
setup/                  laptop setup, network setup, G1_deploy fixes, session check
scripts/                simulator, staged hardware runner, motion converter
records/                ready-to-play arm motion files (see records/README.md)
```

## What is NOT in this repo

The **Street 3302 release** (`policy.onnx`, `interface.json`, the zip, its videos) is **not included**. It must stay within the authorized review group. Get it from the policy author and unzip it to `~/street-3302`. `.gitignore` blocks these files so they can't be committed by accident.

## Safety in one line

Hoist attached, one person with a thumb on **Select**, everyone 1.5–2 m away. **In debug mode, L2+B does not work.** Read [guide 3](docs/guides/03-safety.md) first.

## Credits

Built on [yifeichen2024/G1_deploy](https://github.com/yifeichen2024/G1_deploy) and [unitreerobotics/unitree_sdk2_python](https://github.com/unitreerobotics/unitree_sdk2_python). Street 3302 policy by its authors (not redistributed here).
