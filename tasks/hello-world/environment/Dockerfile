FROM python:3.12-slim-bookworm

# Install common utilities
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
RUN mkdir -p /app
WORKDIR /app

# Default command
CMD ["/bin/bash"]
