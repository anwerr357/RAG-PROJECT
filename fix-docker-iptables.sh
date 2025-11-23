#!/bin/bash

echo "=== Aggressive Docker Network Fix ==="

# Stop Docker completely
echo "1. Stopping Docker service..."
sudo systemctl stop docker
sudo systemctl stop docker.socket
sudo systemctl stop containerd

# Kill any remaining Docker processes
echo "2. Killing any remaining Docker processes..."
sudo pkill -9 dockerd
sudo pkill -9 containerd

# Remove ALL Docker bridge interfaces
echo "3. Removing ALL Docker bridge interfaces..."
for bridge in $(ip link show | grep -oE "br-[a-f0-9]{12}|docker[0-9]*" | cut -d@ -f1); do
    echo "   Removing bridge: $bridge"
    sudo ip link set dev $bridge down 2>/dev/null
    sudo ip link delete $bridge 2>/dev/null
done

# Completely reset iptables
echo "4. Completely resetting iptables..."
# Save current rules just in case
sudo iptables-save > /tmp/iptables-backup-$(date +%s).txt 2>/dev/null

# Reset all iptables
sudo iptables -P INPUT ACCEPT
sudo iptables -P FORWARD ACCEPT
sudo iptables -P OUTPUT ACCEPT
sudo iptables -t nat -F
sudo iptables -t mangle -F
sudo iptables -t filter -F
sudo iptables -t raw -F
sudo iptables -X
sudo iptables -Z

# Also reset IPv6 tables
sudo ip6tables -P INPUT ACCEPT
sudo ip6tables -P FORWARD ACCEPT
sudo ip6tables -P OUTPUT ACCEPT
sudo ip6tables -t nat -F 2>/dev/null
sudo ip6tables -t mangle -F 2>/dev/null
sudo ip6tables -t filter -F
sudo ip6tables -t raw -F 2>/dev/null
sudo ip6tables -X
sudo ip6tables -Z

# Clean Docker network files
echo "5. Cleaning Docker network database..."
sudo rm -rf /var/lib/docker/network/files/*

# Restart Docker daemon
echo "6. Starting Docker service..."
sudo systemctl daemon-reload
sudo systemctl start docker

# Wait for Docker to fully initialize
echo "7. Waiting for Docker to initialize..."
sleep 10

# Verify Docker is working
echo "8. Verifying Docker status..."
sudo systemctl status docker --no-pager | head -10

# Test Docker networking
echo "9. Testing Docker networking..."
docker network ls

echo ""
echo "=== Fix complete! ==="
echo "Now try running your docker-compose again:"
echo "cd /home/user/RAG-PROJECT/RAG && sudo docker-compose up -d"