# Use the official Python image as the base image
FROM python:3.9-slim

# Set the working directory
WORKDIR /app_mmq4_5p

# Copy the requirements.txt file into the container
COPY requirements.txt .
# COPY credentials.json .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Set the GOOGLE_APPLICATION_CREDENTIALS environment variable
ENV GOOGLE_APPLICATION_CREDENTIALS /app/credentials.json

# Copy the rest of the application code into the container
COPY api_mmq4_5p.py api_mmq4_5p.py

# Expose the port the app runs on
EXPOSE 8001:81

# Start the application
CMD ["uvicorn", "api_mmq4_5p:app", "--host", "0.0.0.0", "--port", "81"]