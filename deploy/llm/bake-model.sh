#!/bin/sh
set -eu

# Build-time server is loopback-only; this is not the runtime configuration.
export OLLAMA_HOST=127.0.0.1:11434
ollama serve >/tmp/riskpilot-ollama-build.log 2>&1 &
server_pid=$!
cleanup() {
    kill "$server_pid" 2>/dev/null || true
    wait "$server_pid" 2>/dev/null || true
    rm -f /tmp/riskpilot-ollama-build.log
}
trap cleanup EXIT

attempt=0
until ollama list >/dev/null 2>&1; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 60 ] || ! kill -0 "$server_pid" 2>/dev/null; then
        cat /tmp/riskpilot-ollama-build.log
        exit 1
    fi
    sleep 1
done

ollama pull qwen2.5:3b
mkdir -p /opt/ollama/model-notices
ollama show --license qwen2.5:3b > /opt/ollama/model-notices/LICENSE-Qwen.txt
test -s /opt/ollama/model-notices/LICENSE-Qwen.txt
printf '%s\n' 'Qwen is licensed under the Qwen RESEARCH LICENSE AGREEMENT, Copyright (c) Alibaba Cloud. All Rights Reserved.' > /opt/ollama/model-notices/Notice
ollama list > /opt/ollama/model-notices/MODEL.txt
sha256sum "$OLLAMA_MODELS/manifests/registry.ollama.ai/library/qwen2.5/3b" > /opt/ollama/model-notices/MANIFEST.sha256
