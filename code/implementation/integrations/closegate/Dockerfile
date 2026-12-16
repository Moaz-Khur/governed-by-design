# Gated MCP server for the payment or KYC agent. Build context: code/implementation
#   docker compose --profile closegate up --build closegate-mcp
FROM python:3.12-slim
RUN useradd --uid 1000 --create-home app
WORKDIR /build
COPY python/requirements.txt python/requirements.txt
COPY integrations/closegate/requirements.txt integrations/closegate/requirements.txt
RUN pip install --no-cache-dir -r integrations/closegate/requirements.txt
WORKDIR /app
COPY python/governance ./governance
COPY integrations/closegate/closegate_bank ./closegate_bank
COPY integrations/closegate/bank_policy.yaml ./bank_policy.yaml
COPY config/jurisdictions /config/jurisdiction
ENV JURISDICTION_CONFIG_DIR=/config/jurisdiction PYTHONUNBUFFERED=1 \
    MCP_TRANSPORT=streamable-http MCP_HOST=0.0.0.0 MCP_PORT=8090
USER 1000
EXPOSE 8090
ENTRYPOINT ["python", "-m", "closegate_bank.servers"]
CMD ["payments"]
