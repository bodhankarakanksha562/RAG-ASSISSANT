# RAG Assistant - Deployment Guide

## Project Overview
RAG Assistant is a production-ready Flask web application with user authentication, OpenAI integration, and vector database support for retrieval-augmented generation.

## System Requirements

- **Python**: 3.9 or higher
- **OS**: Linux, macOS, or Windows
- **Memory**: 8GB (16GB recommended for ML models)
- **Disk Space**: 20GB minimum (for models and data)
- **Database**: SQLite (included) or PostgreSQL (for production)

## Quick Deployment

### 1. Clone or Extract the Project

```bash
cd /path/to/rag_project
```

### 2. Create Python Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy example to .env
cp .env.example .env

# Edit .env with your settings
# CRITICAL: Generate a new SECRET_KEY for production:
# python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Initialize Database

```bash
python -c "from src.database import db; db.init_db()"
```

### 6. Create First User (Optional)

```bash
python -c "from src.database import db; db.create_user('admin', 'admin@example.com', 'securepassword')"
```

### 7. Start the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Production Deployment

### Using Gunicorn (Recommended)

```bash
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 --log-level info app:app
```

**Parameters:**
- `-w 4`: 4 worker processes (adjust based on CPU cores)
- `-b 0.0.0.0:5000`: Bind to all interfaces on port 5000
- `--log-level info`: Logging level

### Docker Deployment

```bash
# Build image
docker build -t rag-assistant:latest .

# Run container
docker run -d -p 5000:5000 \
  -e ENVIRONMENT=production \
  -e SECRET_KEY=your-secret-key \
  -e OPENAI_API_KEY=your-api-key \
  -v rag_data:/app/data \
  --name rag-assistant \
  rag-assistant:latest
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Environment Variables (Production)

### Required
- `ENVIRONMENT=production`
- `SECRET_KEY=your-secure-random-key`
- `OPENAI_API_KEY=your-openai-key`

### Optional
- `PORT=5000` (default)
- `LLM_MODEL=gpt-3.5-turbo` (default)
- `EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2`
- `CHROMA_DB_PATH=./data/chroma_db`
- `CHUNK_SIZE=500`
- `TOP_K_RETRIEVAL=5`

## Security Checklist

### Before Production Deployment

- [ ] Generate new `SECRET_KEY` (run: `python -c "import secrets; print(secrets.token_hex(32))"`)
- [ ] Set `ENVIRONMENT=production` in `.env`
- [ ] Configure HTTPS/SSL certificate
- [ ] Set strong database passwords
- [ ] Enable `SESSION_COOKIE_SECURE=True`
- [ ] Review and restrict CORS settings
- [ ] Set up firewall rules
- [ ] Configure logging and monitoring
- [ ] Regular database backups
- [ ] API rate limiting
- [ ] Input validation enabled

### Nginx Configuration Example

```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Database Management

### SQLite (Development/Small Deployments)
Located at `./data/rag_assistant.db`

### PostgreSQL (Production)
```bash
# Install psycopg2
pip install psycopg2-binary

# Configure in .env
SQLITE_DB_PATH=postgresql://user:password@localhost:5432/rag_db
```

## Backup and Recovery

### Backup

```bash
# Backup database
cp data/rag_assistant.db data/backup/rag_assistant.db.backup

# Backup vector store
cp -r data/chroma_db data/backup/chroma_db.backup

# Create archive
tar -czf rag_assistant_backup_$(date +%Y%m%d).tar.gz data/
```

### Restore

```bash
tar -xzf rag_assistant_backup_YYYYMMDD.tar.gz
```

## Monitoring and Logging

### Application Logs
```bash
# View logs
tail -f rag_assistant.log

# Log rotation (with logrotate on Linux)
```

### Health Check
```bash
curl http://localhost:5000/api/health
```

## Performance Optimization

1. **Use Gunicorn with Multiple Workers**: 
   - `gunicorn -w $(nproc) app:app`

2. **Enable Database Connection Pooling**
3. **Cache Retrieval Results**: Use Redis for session/cache
4. **CDN for Static Files**: Serve CSS/JS via CDN
5. **Database Indexing**: Ensure indexes on frequently queried columns

## Troubleshooting

### Port Already in Use
```bash
# Linux/macOS
lsof -i :5000
kill -9 <PID>

# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Database Locked
- Stop the application
- Remove `.db-journal` files
- Restart the application

### Memory Issues
- Reduce `chunk_size` in `.env`
- Disable embedding cache
- Use streaming for large documents

## Support and Documentation

- **Framework**: Flask 3.0+
- **Database**: SQLite / PostgreSQL
- **Vector Store**: Chroma
- **LLM**: OpenAI API

## Version History

- v1.0.0: Initial production release
- Features: User authentication, RAG, document uploads

---

**Last Updated**: February 2026

