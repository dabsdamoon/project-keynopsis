#!/bin/bash

# Keynopsis MVP - Run Script
# This script initializes and runs the Keynopsis newsletter service

set -e  # Exit on error

echo "🚀 Starting Keynopsis MVP..."
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    echo "Please install Python 3.11 or higher"
    exit 1
fi

echo -e "${GREEN}✅ Python 3 found${NC}"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}📦 Creating virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}🔌 Activating virtual environment...${NC}"
source venv/bin/activate || source venv/Scripts/activate

# Install/upgrade dependencies
echo -e "${YELLOW}📥 Installing dependencies...${NC}"
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✅ Dependencies installed${NC}"

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env file not found!${NC}"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo -e "${RED}❗ Please edit .env file with your API keys before continuing${NC}"
    echo ""
    echo "Required keys:"
    echo "  - OPENAI_API_KEY (get from https://platform.openai.com)"
    echo "  - SMTP_USER and SMTP_PASSWORD (Gmail credentials)"
    echo ""
    echo "After editing .env, run this script again."
    exit 1
fi

echo -e "${GREEN}✅ .env file found${NC}"

# Create data directory if not exists
mkdir -p data/images
echo -e "${GREEN}✅ Data directory ready${NC}"

# Initialize database
echo -e "${YELLOW}🗄️  Initializing database...${NC}"
python3 -c "from app.models import init_db; init_db()" > /dev/null 2>&1
echo -e "${GREEN}✅ Database initialized${NC}"

# Check if seed data exists
if [ ! -f "data/ticker_seed.json" ]; then
    echo -e "${YELLOW}⚠️  Ticker seed data not found${NC}"
    echo "Please ensure data/ticker_seed.json exists"
fi

echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✅ Keynopsis MVP is ready!${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "Starting Streamlit app..."
echo ""
echo -e "${YELLOW}📱 Access the app at: http://localhost:8501${NC}"
echo ""
echo -e "${YELLOW}Default credentials:${NC}"
echo "  Username: admin"
echo "  Password: changeme123"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run Streamlit
streamlit run app/main.py \
    --server.port=8501 \
    --server.address=localhost \
    --server.headless=true \
    --browser.gatherUsageStats=false
