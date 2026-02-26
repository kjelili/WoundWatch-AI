FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY apps/clinician-web/package*.json ./

# Install dependencies
RUN npm install

# Copy application code
COPY apps/clinician-web /app

# Expose port
EXPOSE 5173

# Run development server
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
