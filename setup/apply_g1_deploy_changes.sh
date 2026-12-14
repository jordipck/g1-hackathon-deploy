#!/usr/bin/env bash
# Apply the fixes we needed to run G1_deploy's arm controller on our laptop + 23-DoF G1.
# Usage: bash apply_g1_deploy_changes.sh ~/G1_deploy
set -e
R="${1:-$HOME/G1_deploy}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$R"

# 1. Replay recorded joint angles exactly (joint mode instead of workspace IK)
sed -i '/prepare_replay(fp,/s/"workspace"/"joint"/' deploy_real/g1_high_level_controller.py
# 2. pip's logging_mp has no get_logger -> use Python's logging
sed -i 's/^import logging_mp$/import logging/' deploy_real/g1_arm_IK.py
sed -i 's/logging_mp.get_logger(__name__)/logging.getLogger(__name__)/' deploy_real/g1_arm_IK.py
# 3. No RealSense camera on the laptop -> do not open it (QR feature is unused)
sed -i "s/self.vision = VisionQRDetector(model_size='s')/self.vision = None/" deploy_real/g1_high_level_controller.py
# 4. Move the authors' demo motions away: L1/L2 would auto-play them (L2 is part of the L2+B e-stop)
mkdir -p records records_demo_backup
mv records/traj_* records_demo_backup/ 2>/dev/null || true
# 5. Our motion files
cp "$HERE"/records/*.npz records/

grep -n 'mode="joint"' deploy_real/g1_high_level_controller.py
sed -n 10,11p deploy_real/g1_arm_IK.py
grep -n "self.vision = None" deploy_real/g1_high_level_controller.py
ls records/
echo "G1_deploy changes applied."
