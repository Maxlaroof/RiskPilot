#!/bin/sh
set -eu
umask 077

# A missing or malformed secret must never start a public unauthenticated API.
key=${RISKPILOT_LLM_API_KEY:-}
case "$key" in
    ''|*[!0-9a-f]*) echo 'A 64-character lowercase hex LLM API key is required.' >&2; exit 1 ;;
esac
[ "${#key}" -eq 64 ] || { echo 'Invalid LLM API key length.' >&2; exit 1; }
envsubst '${RISKPILOT_LLM_API_KEY}' < /etc/nginx/riskpilot.conf.template > /tmp/riskpilot-nginx.conf
unset key RISKPILOT_LLM_API_KEY

# Only the authenticated gateway listens outside this container's loopback.
export OLLAMA_HOST=127.0.0.1:11435
ollama serve &
server_pid=$!
trap 'kill "$server_pid" 2>/dev/null || true' EXIT
attempt=0
until ollama list >/dev/null 2>&1; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 60 ] || ! kill -0 "$server_pid" 2>/dev/null; then
        exit 1
    fi
    sleep 1
done
exec nginx -c /tmp/riskpilot-nginx.conf -g 'daemon off;'
