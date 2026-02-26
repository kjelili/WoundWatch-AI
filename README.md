# 🩺 WoundWatch AI - Post-Operative Infection Tracker

AI-powered wound monitoring system for proactive post-operative care, preventing infections before they become emergencies.

## 🏗️ Architecture

- **Mobile App** (React Native) - Patient-facing wound capture and check-ins
- **Clinician Dashboard** (React) - Web dashboard for monitoring and triage
- **Backend API** (FastAPI) - REST API for data management
- **AI Inference Service** (PyTorch) - Computer vision wound analysis
- **Worker Service** (Celery) - Background job processing
- **Database** (PostgreSQL) - Data persistence
- **Object Storage** (MinIO/S3) - Image storage
- **Redis** - Caching and job queue

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local development)
- Python 3.10+ (for local development)

### Development Setup

1. **Clone and navigate to project**
```bash
cd "WoundWatch AI"
```

2. **Start all services**
```bash
docker-compose up -d
```

3. **Access services**
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Clinician Dashboard: http://localhost:5173
- MinIO Console: http://localhost:9001 (minio/minio12345)

4. **Run Mobile App** (optional)
```bash
cd apps/mobile
npm install
npm start
```

### Project Structure

```
woundwatch/
├── apps/
│   ├── mobile/              # React Native patient app
│   └── clinician-web/        # React clinician dashboard
├── services/
│   ├── api/                  # FastAPI backend
│   ├── inference/            # AI inference service
│   └── worker/               # Celery worker
├── infra/
│   └── docker-compose.yml    # Full stack orchestration
└── docs/                     # Documentation
```

## 📋 Features

### Patient App
- Guided photo capture with quality checks
- Daily check-in (photo, pain score, temperature, symptoms)
- AI-powered healing timeline visualization
- Medication and care reminders
- Offline support with sync

### Clinician Dashboard
- Risk-ranked patient worklist
- Side-by-side wound timeline comparison
- AI-highlighted concern regions
- Secure messaging and teleconsult
- Audit trail and reporting

### AI Capabilities
- Color-normalized redness scoring
- Wound region segmentation
- Edge detection for dehiscence
- Texture analysis for necrosis/slough
- Temporal change detection
- Explainable AI with heatmaps

## 🔒 Security & Compliance

- HIPAA/GDPR compliant data handling
- Role-based access control (RBAC)
- Full audit logging
- Encrypted data in transit and at rest
- Clinical safety case documentation

## 📚 Documentation

- [API Documentation](./docs/API.md)
- [Deployment Guide](./docs/DEPLOYMENT.md)
- [Clinical Safety](./docs/CLINICAL_SAFETY.md)
- [Development Guide](./docs/DEVELOPMENT.md)

## 🧪 Testing

```bash
# Run API tests
cd services/api && pytest

# Run frontend tests
cd apps/clinician-web && npm test
```

## 📄 License

Proprietary - All rights reserved
