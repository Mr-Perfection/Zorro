#!/bin/bash

# Vercel Deployment Script
# Handles Vercel deployment and environment variable configuration

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Vercel Deployment Script${NC}"
echo "don't forget to run npm run build first to build the frontend"
echo "================================"

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo -e "${RED}❌ Vercel CLI is not installed${NC}"
    echo "Install it with: npm install -g vercel"
    exit 1
fi

# Check if .env.production exists
if [ ! -f ".env.production" ]; then
    echo -e "${RED}❌ .env.production not found${NC}"
    echo "Run ./scripts/setup-env.sh first to configure environment variables"
    exit 1
fi

# Load environment variables
source .env.production

# Verify required variables
REQUIRED_VARS=(
    "NEXT_PUBLIC_SUPABASE_URL"
    "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_OR_ANON_KEY"
    "SUPABASE_SERVICE_ROLE_KEY"
)

echo -e "${GREEN}🔍 Verifying environment variables...${NC}"
for VAR in "${REQUIRED_VARS[@]}"; do
    if [ -z "${!VAR}" ]; then
        echo -e "${RED}❌ Missing required variable: $VAR${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓${NC} $VAR is set"
done

# Determine repo root (one level up from frontend/) and wrap Vercel to run from there
REPO_ROOT="$(cd .. && pwd)"
vc() { vercel --cwd "$REPO_ROOT" "$@"; }

# Ensure the project is linked at the repo root to avoid double "frontend/frontend" resolution
# If there is an existing link in frontend/.vercel, reuse it by copying to repo root
if [ -d ".vercel" ] && [ ! -d "$REPO_ROOT/.vercel" ]; then
	echo -e "${YELLOW}Found existing Vercel link in ./\.vercel; reusing it at repo root...${NC}"
	cp -R .vercel "$REPO_ROOT/.vercel"
fi

if [ ! -d "$REPO_ROOT/.vercel" ]; then
	echo -e "${YELLOW}Linking Vercel project at repository root...${NC}"
	vc link --yes >/dev/null 2>&1 || true
fi

# Configure environment in Vercel first, then deploy once
echo ""
echo -e "${GREEN}📝 Setting production environment variables...${NC}"

# Function to set environment variable
set_env_var() {
    local VAR_NAME=$1
    local VAR_VALUE=$2
    echo -e "${BLUE}Setting $VAR_NAME...${NC}"
	echo "$VAR_VALUE" | vc env add "$VAR_NAME" production --force 2>/dev/null || {
        echo -e "${YELLOW}Variable $VAR_NAME already exists, updating...${NC}"
		vc env rm "$VAR_NAME" production --yes 2>/dev/null || true
		echo "$VAR_VALUE" | vc env add "$VAR_NAME" production
    }
}

# Set all environment variables
set_env_var "NEXT_PUBLIC_SUPABASE_URL" "$NEXT_PUBLIC_SUPABASE_URL"
set_env_var "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_OR_ANON_KEY" "$NEXT_PUBLIC_SUPABASE_PUBLISHABLE_OR_ANON_KEY"
set_env_var "SUPABASE_SERVICE_ROLE_KEY" "$SUPABASE_SERVICE_ROLE_KEY"
set_env_var "NEXT_PUBLIC_ENVIRONMENT" "production"

echo ""
echo -e "${GREEN}✓ Environment variables set${NC}"

# List environment variables
echo ""
echo -e "${GREEN}📋 Current environment variables:${NC}"
vc env ls production

# Redeploy with new environment variables
echo ""
echo -e "${GREEN}🚀 Deploying with environment variables...${NC}"
vc --prod --yes

# Get deployment URL
echo ""
echo -e "${GREEN}🌐 Getting deployment URL...${NC}"
DEPLOYMENT_URL=$(vc ls --prod | grep -oE 'https://[^ ]+' | head -1)

if [ -n "$DEPLOYMENT_URL" ]; then
    echo -e "${GREEN}✅ Deployment complete!${NC}"
    echo ""
    echo -e "🌐 Production URL: ${BLUE}$DEPLOYMENT_URL${NC}"
else
    echo -e "${GREEN}✅ Deployment complete!${NC}"
    echo ""
    echo "Check your deployment at: https://vercel.com/dashboard"
fi

# Domain configuration reminder
echo ""
echo -e "${YELLOW}📌 Domain Configuration:${NC}"
echo "To add your custom domain (zorrohq.com):"
echo "1. Go to your Vercel project settings"
echo "2. Navigate to Domains"
echo "3. Add 'zorrohq.com' and 'www.zorrohq.com'"
echo "4. Configure DNS as instructed by Vercel"
echo ""
echo "DNS Records needed:"
echo "  A Record: @ -> 76.76.21.21"
echo "  CNAME: www -> cname.vercel-dns.com"