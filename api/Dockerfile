# Use the official Python image as the base image
FROM python:3.9-slim

# Set the working directory
WORKDIR /app

# Copy the requirements.txt file into the container
COPY requirements.txt .
# COPY credentials.json .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Set the GOOGLE_APPLICATION_CREDENTIALS environment variable
ENV GOOGLE_APPLICATION_CREDENTIALS /app/credentials.json

# Copy the rest of the application code into the container
COPY api.py api.py

# Expose the port the app runs on
EXPOSE 8000:80

# Start the application
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "80"]