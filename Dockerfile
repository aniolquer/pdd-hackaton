# Multi-stage Dockerfile for Node Living Onboarding Agent

FROM python:3.10-slim as base

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY data/ ./data/
COPY scripts/ ./scripts/
COPY .env.example .env

# Create necessary directories
RUN mkdir -p data src/mock_data attachments

# Generate mock policy PDF
RUN python scripts/seed_data.py

# Initialize database schema
RUN python -m src.database || true

# Expose Streamlit port
EXPOSE 8501

# Default command runs Streamlit UI
CMD ["streamlit", "run", "src/app.py", "--server.address", "0.0.0.0"]
