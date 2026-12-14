# 2. Connect to the robot

The G1's internal network is **192.168.123.0/24** and has **no DHCP**, so the laptop needs a fixed IP.

| Address | What |
|---|---|
| 192.168.123.161 | Locomotion computer (our ping target) |
| 192.168.123.164 | Jetson dev computer (`ssh unitree@192.168.123.164`, password `123`; not needed for these guides) |
| 192.168.123.222 | Our laptop (pick any free address) |

## Steps

1. Plug the Ethernet cable into the robot, and the USB-Ethernet adapter into the laptop.
2. Find the adapter name:
   ```bash
   ip -br link
   ```
   Look for a name starting with `enx...` or `eth...` (ours: `enx9c53223fc307`).
3. One-time setup (replace the name with yours):
   ```bash
   bash setup/setup_network.sh enx9c53223fc307
   ```
4. Each session:
   ```bash
   nmcli con up g1
   ping -c 3 192.168.123.161
   ```
   ✅ `3 received`.

## If the ping fails

| Symptom | Fix |
|---|---|
| `NO-CARRIER` in `ip -br link` | The cable is not seated or the robot is off. Reseat both ends |
| Adapter has no IP (`ip -br addr`) | `nmcli con up g1` |
| In WSL: `172.x` address | WSL can't reach the robot. Boot native Ubuntu |
| Wi-Fi works but the robot doesn't | Fine. Wi-Fi and the cable work at the same time |

Use the adapter name as the last argument of every robot command (e.g. `... enx9c53223fc307`).
