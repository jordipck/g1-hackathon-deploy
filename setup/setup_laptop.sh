#!/usr/bin/env bash
# One-time setup of the Ubuntu laptop for the Unitree G1 (23-DoF).
# Run step by step the first time; it stops on the first error.
set -e

# 1. Miniconda (skip if `conda --version` already works)
if ! command -v conda >/dev/null 2>&1; then
  cd ~
  wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
  bash Miniconda3-latest-Linux-x86_64.sh -b
  ~/miniconda3/bin/conda init
  echo "Close and reopen the Terminal, then run this script again."
  exit 0
fi

# 2. Python 3.10 environment "g1"
eval "$(conda shell.bash hook)"
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main || true
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r || true
conda env list | grep -q "^g1 " || conda create -n g1 python=3.10 -y
conda activate g1
conda install -c conda-forge pinocchio casadi -y
pip install numpy scipy pyyaml onnx onnxruntime mujoco meshcat logging_mp pyrealsense2 qrdet cyclonedds==0.10.2

# 3. Unitree SDK
sudo apt install -y git
[ -d ~/unitree_sdk2_python ] || git clone https://github.com/unitreerobotics/unitree_sdk2_python.git ~/unitree_sdk2_python
pip install -e ~/unitree_sdk2_python

# 4. G1_deploy + our changes
[ -d ~/G1_deploy ] || git clone https://github.com/yifeichen2024/G1_deploy.git ~/G1_deploy
bash "$(dirname "$0")/apply_g1_deploy_changes.sh" ~/G1_deploy

python -c "import pinocchio, casadi, cyclonedds, onnxruntime, unitree_sdk2py; print('setup ok')"
