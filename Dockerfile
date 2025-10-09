# Multi-stage Docker build for PhD-Hunter
# Based on GPL-3.0 licensed components

FROM python:3.11-slim as base

# Metadata
LABEL maintainer="PhD-Hunter Contributors"
LABEL description="Enhanced PhD position hunting tool with LinkedIn and academic sources"
LABEL version="1.0.0"
LABEL license="GPL-3.0"

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    unzip \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Google Chrome
RUN wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list' \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

# Install ChromeDriver
RUN CHROMEDRIVER_VERSION=`curl -sS chromedriver.storage.googleapis.com/LATEST_RELEASE` && \
    wget -O /tmp/chromedriver.zip http://chromedriver.storage.googleapis.com/$CHROMEDRIVER_VERSION/chromedriver_linux64.zip && \
    unzip /tmp/chromedriver.zip chromedriver -d /usr/local/bin/ && \
    chmod +x /usr/local/bin/chromedriver && \
    rm /tmp/chromedriver.zip

# Production stage
FROM base as production

# Create app user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set work directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Install the application
RUN pip install --no-cache-dir -e .

# Create directories for outputs
RUN mkdir -p /app/output /app/logs && \
    chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import phd_hunter; print('OK')" || exit 1

# Default command
CMD ["phd-hunter", "--help"]

# Development stage
FROM base as development

# Install development dependencies
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt

# Copy everything for development
COPY . .

# Install in development mode
RUN pip install --no-cache-dir -e .

# Run as root for development convenience
WORKDIR /app

CMD ["bash"]

# Testing stage
FROM development as testing

# Run tests
RUN python tests/final_validation.py
RUN python tests/master_test_runner.py

# Final production image
FROM production as final

# Expose port (if needed for future web interface)
EXPOSE 8080

# Volume for persistent data
VOLUME ["/app/output", "/app/logs"]

# Runtime configuration
ENV CHROME_OPTIONS="--headless --no-sandbox --disable-dev-shm-usage --disable-gpu --remote-debugging-port=9222"
ENV OUTPUT_DIR="/app/output"
ENV LOG_LEVEL="INFO"

# Entry point script
COPY docker-entrypoint.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["phd-hunter", "--help"]