# 0. What you need

## Hardware

| Item | Notes |
|---|---|
| Unitree G1 EDU, 23-DoF | Charged battery, wireless remote paired |
| Gantry / hoist with harness | Required for every test |
| Laptop with **native Ubuntu** (22.04 or newer; we used 26.04) | WSL does **not** work (it can't reach the robot network). macOS works only for simulation |
| USB-Ethernet adapter + Ethernet cable | The robot has no Wi-Fi access for this; use the cable |
| Laptop charger | Don't let the laptop sleep mid-run |
| Phone | To film each run |

## People

- **Remote holder**: thumb on Select, does nothing else
- **Laptop operator**: types commands, ready on Ctrl+C
- **Hoist operator**: raises and lowers the robot
- **Robot owner / staff**: approves each test

## Files

- This repository
- For Street 3302 only: the release zip from the policy author (not in this repo), plus its SHA-256 digest

## Knowledge

None needed. The guides explain every command. Read [guide 3 (safety)](03-safety.md) before touching the robot.
