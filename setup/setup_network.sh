#!/usr/bin/env bash
# One-time: create a NetworkManager connection "g1" with a fixed IP for the robot network.
# Usage: bash setup/setup_network.sh <adapter-name>   (find it with: ip -br link)
set -e
IF="${1:?usage: setup_network.sh <adapter-name, e.g. enx9c53223fc307>}"
IP="${2:-192.168.123.222/24}"
if nmcli -t -f NAME con show | grep -qx g1; then
  sudo nmcli con modify g1 connection.interface-name "$IF" ipv4.method manual ipv4.addresses "$IP" ipv6.method disabled
else
  sudo nmcli con add type ethernet ifname "$IF" con-name g1 ipv4.method manual ipv4.addresses "$IP" ipv6.method disabled
fi
sudo nmcli con up g1
ip -br addr show "$IF"
ping -c 3 192.168.123.161 && echo "Robot reachable."
