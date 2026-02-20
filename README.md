# RAG Assistant - Production Ready

A secure, scalable Flask web application with user authentication, Retrieval-Augmented Generation (RAG), and document management capabilities.

## Features

✅ **User Authentication** - Secure login/registration with session management  
✅ **Retrieval-Augmented Generation** - OpenAI integration with semantic search  
✅ **Document Management** - Upload and process PDFs, DOCX, and text files  
✅ **Vector Database** - Chroma vector store for semantic retrieval  
✅ **Web Dashboard** - Intuitive user interface  
✅ **Production Ready** - Security hardened and deployment optimized  
✅ **Docker Support** - Containerized deployment option  
✅ **Environment Config** - 12-factor app compliant  

## User Interface

![Dashboard Header](docs/screenshots/dashboard_header.jpg)
*Dashboard overview with real-time statistics and model status.*

![Q&A Section](docs/screenshots/qa_section.jpg)
*Advanced Q&A interface with grounding verification and query expansion.*

![Document Management](docs/screenshots/document_management.jpg)
*Intuitive document management with drag-and-drop upload and status tracking.*

![Analytics Dashboard](docs/screenshots/analytics.jpg)
*Real-time analytics for monitoring system performance and query accuracy.*

![Settings](docs/screenshots/settings.jpg)
*Comprehensive configuration for LLM providers and knowledge graph building.*

## Project Structure

```
rag_project/
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variables template
├── .gitignore               # Git ignore rules
├── Dockerfile               # Container image
├── docker-compose.yml       # Docker Compose configuration
├── DEPLOYMENT.md            # Deployment guide
├── README.md                # This file
│
├── src/                     # Core application modules
│   ├── config.py            # Configuration management
│   ├── database.py          # Database operations
│   ├── rag_assistant.py     # RAG engine
│   ├── retrieval_engine.py  # Retrieval logic
│   ├── document_loader.py   # Document processing
│   └── ...
│
├── templates/               # HTML templates
│   ├── index.html          # Dashboard
│   ├── login.html          # Login page
│   └── register.html       # Registration page
│
├── static/                  # Static assets
│   ├── css/                # Stylesheets
│   ├── js/                 # JavaScript
│   └── ...
│
├── data/                    # Application data
│   ├── chroma_db/          # Vector database
│   ├── documents/          # Sample documents
│   └── uploads/            # User uploads
│
└── tests/                   # Test suite
```

## Quick Start

### Prerequisites
- Python 3.9+
- OpenAI API key ($)
- 8GB+ RAM

### Local Development

```bash
# 1. Clone repository
cd rag_project

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 5. Initialize database
python -c "from src.database import db; db.init_db()"

# 6. Run application
python app.py

# 7. Access application
# http://localhost:5000
```

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Configuration

### Environment Variables

```bash
# Required
ENVIRONMENT=production          # 'development' or 'production'
SECRET_KEY=your-secure-key     # Generate with: python -c "import secrets; print(secrets.token_hex(32))"
OPENAI_API_KEY=sk-...          # Your OpenAI API key

# Optional
PORT=5000
LLM_MODEL=gpt-3.5-turbo
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=500
TOP_K_RETRIEVAL=5
```

See `.env.example` for all available options.

## API Endpoints

### Public
- `GET /api/health` - Health check

### Authenticated
- `POST /api/chat` - Send message to RAG assistant
- `GET /api/documents` - List uploaded documents
- `POST /api/documents` - Upload document
- `DELETE /api/documents/{id}` - Delete document
- `POST /api/retrieve` - Semantic search
- `GET /api/history` - Chat history

## Security Features

🔒 **Production Security**
- Environment-based SECRET_KEY
- HTTPS-only cookies (production)
- CSRF protection with SameSite cookies
- XSS prevention with HTTPOnly flags
- SQL injection protection with ORM
- Rate limiting ready
- Input validation
- Secure session management

## Deployment

### Single Server (Gunicorn + Nginx)

```bash
# Install Gunicorn
pip install gunicorn

# Run
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker Container

```bash
docker build -t rag-assistant .
docker run -d -p 5000:5000 --env-file .env rag-assistant
```

### Cloud Platforms

- **AWS**: Deploy to EC2 or ECS
- **Heroku**: `git push heroku main`
- **Google Cloud**: Deploy to Cloud Run
- **Azure**: Deploy to App Service

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed guides.

## Development

### Running Tests

```bash
pytest tests/
```

### Code Style

```bash
# Format code
black src/ app.py

# Lint
flake8 src/ app.py
```

### Database Migrations

```bash
# Initialize database
python scripts/init_db.py

# Create backup
python scripts/backup_db.py
```

## Troubleshooting

### Authentication Issues
- Ensure `.env` SECRET_KEY is set
- Check cookie settings in production

### OpenAI API Errors
- Verify `OPENAI_API_KEY` is valid
- Check API rate limits
- Ensure account has credits

### Slow Retrieval
- Reduce `CHUNK_SIZE`
- Increase `TOP_K_RETRIEVAL`
- Use GPU if available

### Database Issues
- Check `data/` directory permissions
- Ensure `chroma_db/` is writable
- Backup and restore if corrupted

## Performance Tips

1. Use Gunicorn with multiple workers: `gunicorn -w 8 app:app`
2. Enable caching for documents
3. Use CDN for static files
4. Implement database connection pooling
5. Monitor memory usage with large documents

## Contributing

1. Create feature branch: `git checkout -b feature/amazing`
2. Commit changes: `git commit -am 'Add amazing feature'`
3. Push to branch: `git push origin feature/amazing`
4. Create Pull Request

## Support

- 📖 [Documentation](./DEPLOYMENT.md)
- 🐛 [Report Issues](https://github.com/yourusername/rag-assistant/issues)
- 💬 [Discussions](https://github.com/yourusername/rag-assistant/discussions)

## License

MIT License - See LICENSE file for details

## Credits

Built with:
- Flask - Web framework
- OpenAI - LLM provider
- LangChain - LLM orchestration
- Chroma - Vector database
- Sentence Transformers - Embeddings

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Status**: ✅ Production Ready

