#!/bin/bash
# RAG Assistant Deployment Setup Script
# Usage: bash setup.sh

set -e

echo "================================"
echo "RAG Assistant - Setup Script"
echo "================================"
echo ""

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 is not installed. Please install Python 3.9 or higher.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"
echo ""

# Create virtual environment
echo -e "${YELLOW}Creating virtual environment...${NC}"
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi
echo ""

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo -e "${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip setuptools wheel
echo -e "${GREEN}✓ Pip upgraded${NC}"
echo ""

# Install dependencies
echo -e "${YELLOW}Installing dependencies from requirements.txt...${NC}"
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Create environment file
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    cp .env.example .env
    
    # Generate SECRET_KEY
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    sed -i "s|your-random-secret-key-here-generate-a-new-one-for-production|$SECRET_KEY|" .env
    
    echo -e "${GREEN}✓ .env file created with generated SECRET_KEY${NC}"
else
    echo ".env file already exists. Skipping..."
fi
echo ""

# Create data directories
echo -e "${YELLOW}Creating data directories...${NC}"
mkdir -p data/chroma_db data/uploads logs
echo -e "${GREEN}✓ Data directories created${NC}"
echo ""

# Initialize database
echo -e "${YELLOW}Initializing database...${NC}"
python3 -c "from src.database import db; db.init_db(); print('✓ Database initialized')"
echo ""

# Summary
echo "================================"
echo -e "${GREEN}Setup Complete!${NC}"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your API keys"
echo "2. Run: source venv/bin/activate"
echo "3. Run: python app.py"
echo "4. Open: http://localhost:5000"
echo ""
echo "For Docker deployment:"
echo "  docker-compose up -d"
echo ""
echo "For production deployment:"
echo "  See DEPLOYMENT.md for detailed instructions"
echo ""
