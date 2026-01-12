# Base image (lightweight version of Python)
FROM python:3.9-slim

# Set working directory inside the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install required Python packages
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose port 5000 so Flask can be accessed
EXPOSE 5000

# Start the Flask app when the container runs
CMD ["python", "app.py"]
