# ------------------------------------------
# BASE IMAGE
# ------------------------------------------

# Use a lightweight Python 3.12 Linux image.
FROM python:3.12-slim

# Set the working directory inside the container.
WORKDIR /app

# Prevent Python from generating unnecessary files
# and allow application logs to appear immediately.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ------------------------------------------
# INSTALL DEPENDENCIES
# ------------------------------------------

# Copy the dependency list into the container.
COPY requirements.txt .

# Install the Python packages required by the app.
RUN pip install --no-cache-dir -r requirements.txt

# ------------------------------------------
# COPY APPLICATION FILES
# ------------------------------------------

# Copy the main application and shared modules.
COPY app.py .
COPY data_utils.py .
COPY navigation.py .

# Copy the dashboard pages and datasets.
COPY pages/ ./pages/
COPY data/ ./data/

# Copy the Streamlit theme configuration.
COPY .streamlit/config.toml ./.streamlit/config.toml

# ------------------------------------------
# APPLICATION CONFIGURATION
# ------------------------------------------

# Document the default Cloud Run application port.
EXPOSE 8080

# Start the Streamlit dashboard when the
# container launches.
CMD ["sh", "-c", "python -m streamlit run app.py --server.address=0.0.0.0 --server.port=${PORT:-8080} --server.headless=true"]