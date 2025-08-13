#!/bin/bash

# Complete Production Deployment Script
# Orchestrates both Supabase and Vercel deployments

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

clear

echo -e "${MAGENTA}╔════════════════════════════════════════╗${NC}"
echo -e "${MAGENTA}║     🚀 ZORRO PRODUCTION DEPLOYMENT     ║${NC}"
echo -e "${MAGENTA}╚════════════════════════════════════════╝${NC}"
echo ""

# Check prerequisites
echo -e "${GREEN}📋 Checking prerequisites...${NC}"

# Check Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}✓${NC} Node.js $(node --version)"

# Check npm
if ! command -v npm &> /dev/null; then
    echo -e "${RED}❌ npm is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}✓${NC} npm $(npm --version)"

# Check Supabase CLI
if ! command -v supabase &> /dev/null; then
    echo -e "${RED}❌ Supabase CLI is not installed${NC}"
    echo "Install with: brew install supabase/tap/supabase"
    exit 1
fi
echo -e "${GREEN}✓${NC} Supabase CLI $(supabase --version)"

# Check Vercel CLI
if ! command -v vercel &> /dev/null; then
    echo -e "${RED}❌ Vercel CLI is not installed${NC}"
    echo "Install with: npm install -g vercel"
    exit 1
fi
echo -e "${GREEN}✓${NC} Vercel CLI"

echo ""
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo -e "${GREEN}   STEP 1: SUPABASE CONFIGURATION${NC}"
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo ""

# Get Supabase project reference
echo -e "${YELLOW}Enter your Supabase project reference:${NC}"
echo -e "${BLUE}(This is the part in: https://[PROJECT-REF].supabase.co)${NC}"
read -r PROJECT_REF

if [ -z "$PROJECT_REF" ]; then
    echo -e "${RED}❌ Project reference is required${NC}"
    exit 1
fi

# Deploy to Supabase
echo ""
echo -e "${GREEN}🚀 Deploying to Supabase...${NC}"
./scripts/deploy-supabase.sh "$PROJECT_REF"

echo ""
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo -e "${GREEN}   STEP 2: ENVIRONMENT SETUP${NC}"
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo ""

# Check if env file exists
if [ ! -f ".env.production" ]; then
    echo -e "${YELLOW}Setting up environment variables...${NC}"
    ./scripts/setup-env.sh
else
    echo -e "${GREEN}✓ Environment file exists${NC}"
    echo -e "${YELLOW}Do you want to update environment variables? (y/n)${NC}"
    read -r UPDATE_ENV
    if [ "$UPDATE_ENV" = "y" ] || [ "$UPDATE_ENV" = "Y" ]; then
        ./scripts/setup-env.sh
    fi
fi

echo ""
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo -e "${GREEN}   STEP 3: VERCEL DEPLOYMENT${NC}"
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo ""

# Deploy to Vercel
./scripts/deploy-vercel.sh

echo ""
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo -e "${GREEN}   STEP 4: VERIFICATION${NC}"
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo ""

# Get the deployment URL
echo -e "${GREEN}🔍 Verifying deployment...${NC}"

# Try to get the production URL
PROD_URL=$(vercel ls --prod 2>/dev/null | grep -oE 'https://[^ ]+' | head -1)

if [ -n "$PROD_URL" ]; then
    echo -e "${GREEN}✓ Deployment URL: $PROD_URL${NC}"
    
    # Test the waitlist API
    echo ""
    echo -e "${GREEN}🧪 Testing waitlist API...${NC}"
    
    TEST_EMAIL="test-$(date +%s)@example.com"
    
    RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$PROD_URL/api/waitlist" \
        -H "Content-Type: application/json" \
        -d "{
            \"email\": \"$TEST_EMAIL\",
            \"consent\": true,
            \"persona\": \"engineer\",
            \"use_case\": \"Testing production deployment\"
        }")
    
    if [ "$RESPONSE" = "200" ]; then
        echo -e "${GREEN}✓ Waitlist API is working!${NC}"
    else
        echo -e "${YELLOW}⚠️  Waitlist API returned status: $RESPONSE${NC}"
        echo "This might be normal if the database is still initializing."
    fi
fi

echo ""
echo -e "${MAGENTA}╔════════════════════════════════════════╗${NC}"
echo -e "${MAGENTA}║     ✅ DEPLOYMENT COMPLETE!            ║${NC}"
echo -e "${MAGENTA}╚════════════════════════════════════════╝${NC}"
echo ""

echo -e "${GREEN}📋 Deployment Summary:${NC}"
echo "  • Supabase project: $PROJECT_REF"
if [ -n "$PROD_URL" ]; then
    echo "  • Production URL: $PROD_URL"
fi
echo ""

echo -e "${YELLOW}📌 Next Steps:${NC}"
echo "1. Add custom domain at: https://vercel.com/dashboard"
echo "2. Configure DNS records:"
echo "   • A Record: @ -> 76.76.21.21"
echo "   • CNAME: www -> cname.vercel-dns.com"
echo "3. Test admin access:"
echo "   • Sign up with: stephen@zorrohq.com"
echo "   • Visit: /admin/waitlist"
echo ""

echo -e "${BLUE}📚 Useful Commands:${NC}"
echo "  vercel --prod          # Redeploy"
echo "  vercel env ls          # List environment variables"
echo "  vercel domains add     # Add custom domain"
echo "  supabase db diff       # Check for migrations"
echo ""

echo -e "${GREEN}🎉 Happy shipping!${NC}"