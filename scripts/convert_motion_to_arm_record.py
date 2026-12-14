#!/usr/bin/env python3
"""
Convert a 23-DoF G1 reference motion (.npz with angles_rad, actuator_names, fps)
into an arms-only trajectory that G1_deploy's high-level arm controller can replay
(deploy_real/g1_high_level_controller.py, buttons ↑ then ↓).

Only the arms are converted. Legs, waist and pelvis motion are dropped:
Unitree's built-in controller keeps the robot balanced on its legs.

Usage (run from the G1_deploy repo root):
    python convert_motion_to_arm_record.py g1_23dof_motion.npz records/reversed_wrists_arms.npz

Output columns (same as the controller's own recordings, 50 Hz):
    q(12) | pL(3) | qL(4, xyzw) | pR(3) | qR(4, xyzw)
q order = config_high_level.yaml action_joints = motors
    15 L shoulder pitch, 16 L shoulder roll, 17 L shoulder yaw, 18 L elbow,
    19 L wrist roll,     21 L wrist yaw,
    22 R shoulder pitch, 23 R shoulder roll, 24 R shoulder yaw, 25 R elbow,
    26 R wrist roll,     28 R wrist yaw
"""
import argparse
import numpy as np

ARM_ORDER = [
    "left_shoulder_pitch_joint", "left_shoulder_roll_joint", "left_shoulder_yaw_joint",
    "left_elbow_joint", "left_wrist_roll_joint", "left_wrist_yaw_joint",
    "right_shoulder_pitch_joint", "right_shoulder_roll_joint", "right_shoulder_yaw_joint",
    "right_elbow_joint", "right_wrist_roll_joint", "right_wrist_yaw_joint",
]
# Controller default pose (config_high_level.yaml default_angles), used for the ease-out.
DEFAULT = np.array([0.2, 0.2, 0.0, 0.9, -0.05, -0.16, 0.2, -0.2, 0.0, 0.9, -0.03, -0.02])
# Joint limits from deploy_real/assets/g1_body29_hand14.urdf (rad), shrunk by a safety margin.
LIMITS_DEG = {
    "shoulder_pitch": (-177.0, 153.0), "elbow": (-60.0, 120.0),
    "wrist_roll": (-113.0, 113.0), "wrist_yaw": (-92.5, 92.5), "shoulder_yaw": (-150.0, 150.0),
    "left_shoulder_roll": (-91.0, 129.0), "right_shoulder_roll": (-129.0, 91.0),
}


def limits_for(name):
    side = name.split("_")[0]
    for key in (f"{side}_shoulder_roll",):
        if key in name:
            return LIMITS_DEG[key]
    for key, lim in LIMITS_DEG.items():
        if key in name:
            return lim
    raise KeyError(name)


def smoothstep(n):
    s = np.linspace(0.0, 1.0, n)
    return s * s * (3 - 2 * s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("motion", help="input .npz (angles_rad, actuator_names, fps)")
    ap.add_argument("out", help="output .npz, put it in G1_deploy/records/")
    ap.add_argument("--dt", type=float, default=0.02, help="controller step, s (default 0.02)")
    ap.add_argument("--speed", type=float, default=1.0, help="<1 plays slower, e.g. 0.5 for a first test")
    ap.add_argument("--margin-deg", type=float, default=5.0, help="keep this far from joint limits")
    ap.add_argument("--ease-out", type=float, default=4.0, help="seconds to blend back to the default pose")
    ap.add_argument("--urdf", default="deploy_real/assets/g1_body29_hand14.urdf")
    ap.add_argument("--mesh-dir", default="deploy_real/assets/")
    a = ap.parse_args()

    z = np.load(a.motion)
    names = [str(n) for n in z["actuator_names"]]
    ang = np.asarray(z["angles_rad"], dtype=float)
    fps = float(z["fps"])

    # 1) pick arm columns; wrist yaw is not in a 23-DoF motion, so hold it at 0
    q_src = np.zeros((len(ang), len(ARM_ORDER)))
    for j, n in enumerate(ARM_ORDER):
        if n in names:
            q_src[:, j] = ang[:, names.index(n)]
        elif "wrist_yaw" in n:
            q_src[:, j] = 0.0
        else:
            raise SystemExit(f"motion has no column {n}")

    # 2) resample to the controller rate (optionally slowed down)
    t_src = np.arange(len(ang)) / fps
    dur = t_src[-1] / a.speed
    t_out = np.arange(0.0, dur + 1e-9, a.dt)
    q = np.stack([np.interp(t_out * a.speed, t_src, q_src[:, j]) for j in range(q_src.shape[1])], 1)

    # 3) clamp to joint limits minus margin
    clipped = {}
    for j, n in enumerate(ARM_ORDER):
        lo, hi = limits_for(n)
        lo, hi = np.radians(lo + a.margin_deg), np.radians(hi - a.margin_deg)
        k = int(((q[:, j] < lo) | (q[:, j] > hi)).sum())
        if k:
            clipped[n] = k
        q[:, j] = np.clip(q[:, j], lo, hi)

    # 4) ease back to the controller's default pose at the end
    n_out = int(round(a.ease_out / a.dt))
    if n_out > 0:
        w = smoothstep(n_out)[:, None]
        q = np.vstack([q, (1 - w) * q[-1] + w * DEFAULT])

    # 5) hand poses by forward kinematics, same model and L_ee/R_ee frames as g1_arm_IK.py
    import pinocchio as pin
    robot = pin.RobotWrapper.BuildFromURDF(a.urdf, a.mesh_dir)
    keep = set(ARM_ORDER)
    lock = [robot.model.names[i] for i in range(1, robot.model.njoints) if robot.model.names[i] not in keep]
    red = robot.buildReducedRobot(list_of_joints_to_lock=lock,
                                  reference_configuration=np.zeros(robot.model.nq))
    m = red.model
    assert [m.names[i] for i in range(1, m.njoints)] == ARM_ORDER, "joint order mismatch"
    for fr, jn in (("L_ee", "left_wrist_yaw_joint"), ("R_ee", "right_wrist_yaw_joint")):
        m.addFrame(pin.Frame(fr, m.getJointId(jn), pin.SE3(np.eye(3), np.array([0.05, 0, 0])),
                             pin.FrameType.OP_FRAME))
    d = m.createData()
    fl, fr_ = m.getFrameId("L_ee"), m.getFrameId("R_ee")
    rows = []
    for qi in q:
        pin.forwardKinematics(m, d, qi)
        pin.updateFramePlacements(m, d)
        TL, TR = d.oMf[fl], d.oMf[fr_]
        rows.append(np.hstack([qi,
                               TL.translation, pin.Quaternion(TL.rotation).coeffs(),
                               TR.translation, pin.Quaternion(TR.rotation).coeffs()]))
    traj = np.array(rows)

    np.savez_compressed(a.out, traj=traj, dt=a.dt,
                        note="cols=[q(12)|pL(3)|qL(4)|pR(3)|qR(4)]")
    vel = np.degrees(np.abs(np.diff(q, axis=0)).max(0) / a.dt)
    print(f"saved {a.out}: {traj.shape[0]} frames x {traj.shape[1]} cols, "
          f"{traj.shape[0] * a.dt:.1f} s at {1 / a.dt:.0f} Hz (speed {a.speed})")
    print("clamped samples:", clipped or "none")
    print("peak joint speed deg/s:", dict(zip(ARM_ORDER, np.round(vel, 1))))


if __name__ == "__main__":
    main()
