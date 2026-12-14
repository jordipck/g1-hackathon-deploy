# 1. Laptop setup

Assumes Ubuntu is already installed (dual boot is fine; turn off BitLocker / device encryption on Windows first).

## Terminal basics

- Open the Terminal: **Ctrl+Alt+T**
- Paste: **Ctrl+Shift+V** (plain Ctrl+V does not work)
- Copy: **Ctrl+Shift+C**
- **Ctrl+C stops the running program.** It does not copy.

## Option A: one script

```bash
cd ~
git clone https://github.com/jordipck/g1-hackathon-deploy.git   # or unzip this repo to ~/g1-hackathon-deploy
cd g1-hackathon-deploy
bash setup/setup_laptop.sh
```

The first run installs Miniconda and asks you to **close and reopen the Terminal**. Then run the same script again. It finishes with `setup ok`.

If `git` is missing: `sudo apt install git -y`.

## Option B: by hand (same steps)

```bash
# Miniconda
cd ~ && wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh -b && ~/miniconda3/bin/conda init
# close + reopen the Terminal

# accept conda Terms of Service (otherwise conda create fails)
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r

# Python 3.10 environment (NOT the default 3.14: cyclonedds won't build)
conda create -n g1 python=3.10 -y
conda activate g1
conda install -c conda-forge pinocchio casadi -y
pip install numpy scipy pyyaml onnx onnxruntime mujoco meshcat logging_mp pyrealsense2 qrdet cyclonedds==0.10.2

# Unitree SDK (not on PyPI)
git clone https://github.com/unitreerobotics/unitree_sdk2_python.git ~/unitree_sdk2_python
pip install -e ~/unitree_sdk2_python

# G1_deploy + our fixes + our motion files
git clone https://github.com/yifeichen2024/G1_deploy.git ~/G1_deploy
bash ~/g1-hackathon-deploy/setup/apply_g1_deploy_changes.sh ~/G1_deploy
```

## Check

```bash
conda activate g1
python -c "import pinocchio, casadi, cyclonedds, onnxruntime, unitree_sdk2py; print('ok')"
```

**Every new Terminal:** run `conda activate g1`. The prompt must start with `(g1)`.

## What `apply_g1_deploy_changes.sh` changes in G1_deploy

| File | Change | Why |
|---|---|---|
| `deploy_real/g1_high_level_controller.py` | replay `mode="joint"` | Play exact joint angles |
| `deploy_real/g1_arm_IK.py` | `logging_mp.get_logger` → `logging.getLogger` | pip's `logging_mp` lacks `get_logger` |
| `deploy_real/g1_high_level_controller.py` | `self.vision = None` | No RealSense camera on the laptop |
| `records/traj_*` → `records_demo_backup/` | moved | L1/L2 would auto-play the authors' demos (L2 is part of the L2+B e-stop) |
| `records/` | our `.npz` files copied in | Ready to play |
