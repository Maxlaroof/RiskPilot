FROM ollama/ollama:0.40.21@sha256:8079c3b9ed3c128e1eb2f5f59157f5ad895b7050eb8a9fcd4c06f496b282c3fd

ENV OLLAMA_MODELS=/opt/ollama/models \
    OLLAMA_NUM_PARALLEL=1 \
    OLLAMA_MAX_LOADED_MODELS=1 \
    OLLAMA_CONTEXT_LENGTH=4096 \
    OLLAMA_KEEP_ALIVE=0

COPY bake-model.sh /usr/local/bin/riskpilot-bake-model.sh
RUN sh /usr/local/bin/riskpilot-bake-model.sh

# Install after baking the model so existing model layers can be reused.
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends nginx-light gettext-base \
    && rm -rf /var/lib/apt/lists/*
COPY nginx.conf.template /etc/nginx/riskpilot.conf.template
COPY start-server.sh /usr/local/bin/riskpilot-start-server.sh

EXPOSE 11434
ENTRYPOINT ["/bin/sh", "/usr/local/bin/riskpilot-start-server.sh"]
CMD []
