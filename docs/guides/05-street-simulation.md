# 5. Street 3302 in simulation

Runs the full-body dance in MuJoCo on the laptop. **No robot connection**: the script never loads the robot SDK.

## Get the release (not in this repo)

1. Get `G1-Street-3302-Deployment-Security.zip` and its SHA-256 from the policy author.
2. Check it:
   ```bash
   sha256sum ~/Downloads/G1-Street-3302-Deployment-Security.zip
   ```
   It must match the digest from the author (ours: `9cae3c2e…87a7`).
3. Unzip into a new folder:
   ```bash
   mkdir ~/street-3302
   python3 -m zipfile -e ~/Downloads/G1-Street-3302-Deployment-Security.zip ~/street-3302
   ```

## Run

```bash
conda activate g1
python ~/g1-hackathon-deploy/scripts/street_sim_viewer.py --package ~/street-3302 --repo ~/G1_deploy
```

✅ `[CHECK] policy.onnx SHA-256 matches Street 3302`, then a 3D window opens.

| Key | Action |
|---|---|
| SPACE | Practice e-stop (all joints damped, like L2+B) |
| R | Restart the dance |
| Close window | Quit |

No display (e.g. over SSH): add `--headless` to run once and print `[RESULT] done at t = 22.4 s`.

## What to watch

The dance is 22.4 s: a standing start, deep wide crouches with a leg lift (about 4–10 s), crossed arms and side steps (about 12–18 s), and back to standing. Learn what normal looks like before the real robot.
