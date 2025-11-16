#!/bin/bash

if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

echo "Setting up OpenSearch hybrid search pipeline"

OS_URL=${OPENSEARCH_URL:?Error: OPENSEARCH_URL environment variable is not set}
PIPELINE_NAME="nlp-search-pipeline"

if curl -fs "$OS_URL/_search/pipeline/$PIPELINE_NAME" >/dev/null; then
  echo "Pipeline '$PIPELINE_NAME' already exists"
  exit 0
fi


curl -s -X PUT "$OS_URL/_search/pipeline/$PIPELINE_NAME" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Post processor for hybrid search",
    "phase_results_processors": [
      {
        "normalization-processor": {
          "normalization": { "technique": "min_max" },
          "combination": {
            "technique": "arithmetic_mean",
            "parameters": { "weights": [0.3, 0.7] }
          }
        }
      }
    ]
  }' | jq .


echo "✅ Hybrid pipeline created successfully."