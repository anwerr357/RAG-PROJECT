#!/bin/bash

docker compose up -d

max_attempts=30
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if docker exec ollama ollama list; then
        break
    fi

    echo -e "Waiting for Ollama service to be ready..."
    sleep 5

    attempt=$((attempt + 1))
done

if [ $attempt -eq $max_attempts ]; then
    echo -e "Timeout: Ollama container failed to start properly"
    exit 1
fi

docker exec -it ollama ollama pull llama3.2:1b

echo "Services started successfully."