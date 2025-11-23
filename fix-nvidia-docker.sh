#!/bin/bash
# Fix NVIDIA Docker runtime configuration

echo "Configuring Docker to use NVIDIA runtime..."

# Update daemon.json to set nvidia as default runtime
cat > /tmp/daemon.json << 'EOF'
{
    "runtimes": {
        "nvidia": {
            "args": [],
            "path": "nvidia-container-runtime"
        }
    },
    "default-runtime": "nvidia"
}
EOF

sudo cp /tmp/daemon.json /etc/docker/daemon.json
rm /tmp/daemon.json

echo "Restarting Docker daemon..."
sudo systemctl restart docker

echo "Waiting for Docker to restart..."
sleep 5

echo "Verifying configuration..."
docker info | grep -i "default runtime"

echo ""
echo "Done! Now you can run: sudo bash scripts/start-containers.sh"
