# Deployment Guide

## Prerequisites

- Docker & Docker Compose installed
- At least 8GB RAM available
- 20GB free disk space

## Quick Start

### 1. Clone and Navigate

```bash
cd "WoundWatch AI"
```

### 2. Environment Configuration

Create a `.env` file in the root directory (optional, defaults are provided):

```env
# Database
DATABASE_URL=postgresql+psycopg://postgres:postgres@db:5432/woundwatch

# Redis
REDIS_URL=redis://redis:6379/0

# S3/MinIO
S3_ENDPOINT=http://minio:9000
S3_ACCESS_KEY=minio
S3_SECRET_KEY=minio12345
S3_BUCKET=woundwatch-images

# Security (CHANGE IN PRODUCTION!)
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API URLs
API_URL=http://localhost:8000
INFER_URL=http://localhost:8001
```

### 3. Start Services

```bash
cd infra
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- Redis (port 6379)
- MinIO object storage (ports 9000, 9001)
- API service (port 8000)
- Inference service (port 8001)
- Worker service (background)
- Clinician web dashboard (port 5173)

### 4. Initialize MinIO Bucket

1. Access MinIO console: http://localhost:9001
2. Login with: `minio` / `minio12345`
3. Create bucket: `woundwatch-images`

### 5. Access Services

- **API Documentation**: http://localhost:8000/docs
- **Clinician Dashboard**: http://localhost:5173
- **MinIO Console**: http://localhost:9001

## Production Deployment

### Security Checklist

1. **Change default passwords**:
   - Database password
   - MinIO credentials
   - SECRET_KEY in environment

2. **Configure HTTPS**:
   - Use reverse proxy (nginx/traefik)
   - Obtain SSL certificates (Let's Encrypt)

3. **Database Security**:
   - Use strong passwords
   - Enable SSL connections
   - Restrict network access

4. **Object Storage**:
   - Use production S3 (AWS, MinIO cluster)
   - Enable encryption at rest
   - Configure bucket policies

5. **API Security**:
   - Configure CORS properly
   - Enable rate limiting
   - Use API gateway/WAF

### Docker Compose Production

Modify `docker-compose.yml` for production:

- Remove development volumes
- Add resource limits
- Configure health checks
- Set up logging
- Use production images

### Scaling

- **API**: Scale horizontally with load balancer
- **Inference**: Scale based on GPU availability
- **Worker**: Scale based on queue depth
- **Database**: Use read replicas for queries

## Monitoring

### Health Checks

All services expose health endpoints:
- API: `GET /health`
- Inference: `GET /health`

### Logs

```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f api
```

### Database Migrations

```bash
# Run migrations (when using Alembic)
docker-compose exec api alembic upgrade head
```

## Troubleshooting

### Services won't start

1. Check port availability
2. Verify Docker resources
3. Check logs: `docker-compose logs`

### Database connection errors

1. Verify database is healthy: `docker-compose ps`
2. Check DATABASE_URL environment variable
3. Ensure database is ready before API starts

### Image upload fails

1. Verify MinIO is running
2. Check bucket exists
3. Verify S3 credentials

## Backup & Recovery

### Database Backup

```bash
docker-compose exec db pg_dump -U postgres woundwatch > backup.sql
```

### Restore

```bash
docker-compose exec -T db psql -U postgres woundwatch < backup.sql
```

### Object Storage Backup

Use MinIO client or S3 sync tools to backup images.
