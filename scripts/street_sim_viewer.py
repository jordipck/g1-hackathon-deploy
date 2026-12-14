#!/usr/bin/env python3
"""
Street 3302 - full-body dance in MuJoCo SIMULATION ONLY.

This program has NO robot connection: it never imports unitree_sdk2py or
cyclonedds and never opens a network socket. Raw policy actions are turned
into *simulated* joint targets only (as the package requires).

Usage (inside the g1 conda env):
    python street_sim_viewer.py --package ~/street-3302 --repo ~/G1_deploy

Keys in the 3D window:
    SPACE  practice emergency stop  (all joints -> damping, like L2+B)
    R      restart the dance from the beginning
    Close the window or Ctrl+C in the Terminal to quit.
"""
import argparse, hashlib, json, math, os, re, sys, time
from pathlib import Path

import numpy as np

for bad in ("unitree_sdk2py", "cyclonedds"):
    if bad in sys.modules:
        sys.exit(f"Refusing to run: {bad} is loaded. This viewer is simulation only.")

import mujoco
import mujoco.viewer
import onnxruntime as ort

POLICY_SHA256 = "d2aa55fbd496e2f56509212fc3bf180da1d7174e230b97845bf4a8ecdf46a2db"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", required=True, help="folder with policy.onnx and interface.json")
    ap.add_argument("--repo", default=str(Path.home() / "G1_deploy"), help="G1_deploy folder (for the robot model)")
    ap.add_argument("--speed", type=float, default=1.0, help="playback speed of the window (1.0 = real time)")
    ap.add_argument("--headless", action="store_true", help="no window, just run one dance and print a summary")
    a = ap.parse_args()

    pkg = Path(a.package).expanduser()
    repo = Path(a.repo).expanduser()
    pol, itf = pkg / "policy.onnx", pkg / "interface.json"
    for p in (pol, itf):
        if not p.exists():
            sys.exit(f"Missing {p}. Check the --package folder.")

    got = sha256(pol)
    if got != POLICY_SHA256:
        sys.exit(f"policy.onnx hash mismatch!\n  expected {POLICY_SHA256}\n  got      {got}\nStop: wrong or modified file.")
    print("[CHECK] policy.onnx SHA-256 matches Street 3302")

    C = json.load(open(itf))
    xml_path = repo / "g1_23dof.xml"
    mesh_dir = repo / "deploy_mujoco" / "meshes"
    if not xml_path.exists() or not mesh_dir.exists():
        sys.exit(f"Robot model not found in {repo}. Did you git clone G1_deploy?")
    xml = xml_path.read_text().replace('meshdir="meshes"', f'meshdir="{mesh_dir}"')
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    m.opt.timestep = 1.0 / C["physics_hz"]

    names = C["joint_order"]
    if names != [m.actuator(i).name for i in range(m.nu)]:
        sys.exit("Joint order in interface.json does not match the robot model. Stop.")
    for i, n in enumerate(names):
        m.dof_armature[m.joint(n).dofadr[0]] = C["joint_armature"][i]

    urdf = (repo / "deploy_real" / "assets" / "g1_body29_hand14.urdf").read_text()
    eff = np.array([float(re.search(r'<joint name="%s".*?effort="([\d.]+)"' % n, urdf, re.S).group(1)) for n in names])

    kp, kd = np.array(C["kp"]), np.array(C["kd"])
    dflt = np.array(C["default_joint_pos"])
    sc = np.array(C["output"]["scale"])
    lim = np.array(C["output"]["joint_limits"])
    qadr = [m.joint(n).qposadr[0] for n in names]
    vadr = [m.joint(n).dofadr[0] for n in names]
    T = C["phase_period_s"]["R1"]
    hz = C["control_hz"]
    dec = C["physics_hz"] // hz
    ticks = int(round(T * hz))

    sess = ort.InferenceSession(str(pol), providers=["CPUExecutionProvider"])
    print(f"[POLICY] loaded. Dance length {T:.1f} s, control {hz} Hz, physics {C['physics_hz']} Hz")

    st = {"act": np.zeros(23, np.float32), "tick": 0, "estop": False, "restart": False}

    def reset():
        mujoco.mj_resetData(m, d)
        d.qpos[:3] = C["reset"]["base_xyz_m"]
        d.qpos[3:7] = C["reset"]["base_quaternion_wxyz"]
        d.qpos[qadr] = C["reset"]["joint_rad"]
        mujoco.mj_forward(m, d)
        st.update(act=np.zeros(23, np.float32), tick=0, estop=False, restart=False)
        print("\n[SIM] dance start")

    def control_step():
        """one 40 Hz policy step + 10 physics steps. returns 'fell' / 'done' / None"""
        if st["estop"]:
            for _ in range(dec):
                d.ctrl[:] = np.clip(-8.0 * d.qvel[vadr], -eff, eff)   # damping: kp=0, kd=8
                mujoco.mj_step(m, d)
            return None
        t = st["tick"] / hz
        ph = 2 * math.pi * t / T
        rot = np.zeros(9); mujoco.mju_quat2Mat(rot, d.qpos[3:7])
        g = rot.reshape(3, 3).T @ np.array([0, 0, -1.0])
        obs = np.concatenate([d.qvel[3:6], g, C["command"], [math.sin(ph), math.cos(ph)],
                              d.qpos[qadr] - dflt, d.qvel[vadr], st["act"]]).astype(np.float32)[None]
        act = sess.run(["actions"], {"obs": obs})[0][0]
        if not np.all(np.isfinite(act)):
            print("[SAFETY] non-finite action -> stop"); st["estop"] = True; return None
        st["act"] = act
        tgt = np.clip(dflt + sc * act, lim[:, 0], lim[:, 1])     # simulated targets only
        for _ in range(dec):
            d.ctrl[:] = np.clip(kp * (tgt - d.qpos[qadr]) - kd * d.qvel[vadr], -eff, eff)
            mujoco.mj_step(m, d)
        st["tick"] += 1
        if d.qpos[2] < 0.42 or -g[2] < 0.45:
            return "fell"
        if st["tick"] >= ticks:
            return "done"
        if st["tick"] % hz == 0:
            print(f"\r[SIM] t = {t:5.1f} / {T:.1f} s   pelvis height {d.qpos[2]:.2f} m", end="", flush=True)
        return None

    reset()

    if a.headless:
        while True:
            r = control_step()
            if r:
                print(f"\n[RESULT] {r} at t = {st['tick']/hz:.1f} s")
                return

    def key(k):
        if k == 32:            # space
            st["estop"] = True
            print("\n[E-STOP PRACTICE] damping mode. Press R to restart.")
        elif k in (82, 114):   # R / r
            st["restart"] = True

    with mujoco.viewer.launch_passive(m, d, key_callback=key) as v:
        v.cam.distance, v.cam.elevation, v.cam.azimuth = 3.0, -15, 150
        period = 1.0 / hz / a.speed
        nxt = time.perf_counter()
        hold_until = None
        while v.is_running():
            if st["restart"]:
                reset(); hold_until = None
            if hold_until is None:
                r = control_step()
                if r == "fell":
                    print("\n[SIM] robot FELL in simulation. Restarting in 3 s.")
                    hold_until = time.perf_counter() + 3
                elif r == "done":
                    print("\n[SIM] dance finished. Restarting in 3 s.")
                    hold_until = time.perf_counter() + 3
            elif time.perf_counter() > hold_until:
                reset(); hold_until = None
            v.cam.lookat[:] = d.qpos[:3]
            v.sync()
            nxt += period
            time.sleep(max(0.0, nxt - time.perf_counter()))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nbye")
