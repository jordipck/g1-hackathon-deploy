# 3. Safety and emergency stop

Read this with everyone present before any robot run.

## Rules

1. **Hoist attached for every run.** Feet off the floor unless the guide says otherwise.
2. **Everyone at least 1.5 m away** (2 m when the legs move).
3. **One person on the remote**, thumb next to **Select**, doing nothing else.
4. **Anyone can say STOP.** Everyone reacts at once.
5. **Film every run.**
6. **Rest the motors 5–10 minutes** between full-body runs.
7. The robot belongs to its owner: get their OK for each test.

## Robot modes and their stops

| Mode | How to enter | Legs controlled by | Stops that work |
|---|---|---|---|
| **Normal** | Staff's usual start-up | Unitree (balanced) | **L2+B** (damping), **Select**, **Ctrl+C** |
| **Debug** | **L2+R2** while hanging and limp | Our program only | **Select**, **Ctrl+C**, battery button. **L2+B does NOT work** |
| Leave debug | Restart the robot while hanging | | |

The G1 has **no separate hardware e-stop button**. The hoist is the real safety net; the battery power button is the last resort.

## Stop ladder

1. Say **STOP**.
2. Remote: **Select**. Laptop: **Ctrl+C**. Normal mode: also **L2+B**.
3. Last resort: battery power button. The hoist holds the robot.

## Remote buttons used by these programs

| Button | Arm program (normal mode) | Street hardware runner (debug mode) |
|---|---|---|
| Select | Stop (arms soft) and exit | Stop (all joints soft) |
| ↑ / ↓ | Move to start pose / play | — |
| START | — | Start the dance |
| L1 / L2 | Disabled by our setup (demo files moved) | — |
| Y / A | Don't press (Y: arms limp, A: record) | — |

Tap buttons. Don't hold them.

## Stop at once if

Shaking or buzzing, a sudden jerk, a joint moving the wrong way, a strong tilt, a foot slipping, anything touching the frame or a person, or an error in the Terminal.
