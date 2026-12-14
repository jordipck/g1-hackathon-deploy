#!/usr/bin/env bash
# Pre-run check. Usage: bash setup/check.sh [adapter-name]
IF="${1:-enx9c53223fc307}"
ok(){ echo "  [OK]   $1"; }; bad(){ echo "  [FAIL] $1"; FAIL=1; }
eval "$(conda shell.bash hook 2>/dev/null)"; conda activate g1 2>/dev/null
echo "G1 pre-run check"
[ "$CONDA_DEFAULT_ENV" = "g1" ] && ok "conda env g1" || bad "conda env g1 (run setup/setup_laptop.sh)"
python -c "import pinocchio, casadi, cyclonedds, onnxruntime, unitree_sdk2py" 2>/dev/null && ok "python packages" || bad "python packages"
[ -d ~/G1_deploy ] && ok "~/G1_deploy" || bad "~/G1_deploy missing"
grep -q 'mode="joint"' ~/G1_deploy/deploy_real/g1_high_level_controller.py 2>/dev/null && ok "G1_deploy fixes applied" || bad "G1_deploy fixes (run setup/apply_g1_deploy_changes.sh)"
ls ~/G1_deploy/records/traj_* >/dev/null 2>&1 && bad "demo traj_* files still in records/ (L1/L2 would play them)" || ok "demo motions moved out"
ip -br link show "$IF" >/dev/null 2>&1 && ok "adapter $IF present" || bad "adapter $IF not found (ip -br link)"
ping -c 2 -W 1 192.168.123.161 >/dev/null 2>&1 && ok "robot 192.168.123.161 reachable" || bad "robot not reachable (nmcli con up g1, cable, power)"
[ -f ~/street-3302/policy.onnx ] && ok "Street 3302 package in ~/street-3302" || echo "  [--]   Street 3302 package not found (only needed for guides 5-6)"
[ -z "$FAIL" ] && echo "All good." || { echo "Fix the FAIL lines first."; exit 1; }
