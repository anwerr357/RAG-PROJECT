#!/bin/bash

echo "Stopping Docker service..."
sudo systemctl stop docker
    
echo "Cleaning up orphaned bridge interfaces..."
for bridge in $(ip link show | grep -E "br-[a-f0-9]{12}" | cut -d: -f2 | tr -d ' '); do
    echo "Removing bridge: $bridge"
    sudo ip link set dev $bridge down 2>/dev/null
    sudo ip link delete $bridge type bridge 2>/dev/null
done

echo "Flushing iptables rules..."
sudo iptables -P INPUT ACCEPT
sudo iptables -P FORWARD ACCEPT
sudo iptables -P OUTPUT ACCEPT
sudo iptables -t nat -F
sudo iptables -t mangle -F
sudo iptables -t filter -F
sudo iptables -t raw -F
sudo iptables -X

echo "Starting Docker service..."
sudo systemctl start docker

echo "Waiting for Docker to initialize..."
sleep 5

echo "Docker network status:"
docker network ls

echo "Fix complete! Try running docker-compose again."