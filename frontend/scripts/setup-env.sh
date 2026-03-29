#!/bin/bash

# Environment Setup Script
# Interactive setup for production environment variables

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

echo -e "${GREEN}🔧 Environment Setup Script${NC}"
echo "================================"
echo ""

# Function to validate URL
validate_url() {
    if [[ $1 =~ ^https?:// ]]; then
        return 0
    else
        return 1
    fi
}

# Function to validate key format (basic check)
validate_key() {
    if [[ ${#1} -gt 20 ]]; then
        return 0
    else
        return 1
    fi
}

# Check if .env.production exists
if [ -f ".env.production" ]; then
    echo -e "${YELLOW}⚠️  .env.production already exists${NC}"
    echo "Do you want to overwrite it? (y/n)"
    read -r OVERWRITE
    if [ "$OVERWRITE" != "y" ] && [ "$OVERWRITE" != "Y" ]; then
        echo "Setup cancelled"
        exit 0
    fi
fi

echo -e "${BLUE}📝 Please provide your Supabase credentials${NC}"
echo "You can find these in your Supabase Dashboard:"
echo "Settings → API → Project URL & API Keys"
echo ""

# Get Supabase URL
while true; do
    echo -e "${YELLOW}1. Supabase Project URL:${NC}"
    echo -e "${BLUE}   Example: https://abcdefgh.supabase.co${NC}"
    read -r SUPABASE_URL
    
    if validate_url "$SUPABASE_URL"; then
        echo -e "${GREEN}✓ Valid URL format${NC}"
        break
    else
        echo -e "${RED}❌ Invalid URL. Must start with https://${NC}"
    fi
done

# Get Anon Key
while true; do
    echo ""
    echo -e "${YELLOW}2. Supabase Anon/Public Key:${NC}"
    echo -e "${BLUE}   (This is the shorter key, starts with 'eyJ...')${NC}"
    read -r ANON_KEY
    
    if validate_key "$ANON_KEY"; then
        echo -e "${GREEN}✓ Key accepted${NC}"
        break
    else
        echo -e "${RED}❌ Key seems too short. Please check and try again${NC}"
    fi
done

# Get Service Role Key
while true; do
    echo ""
    echo -e "${YELLOW}3. Supabase Service Role Key:${NC}"
    echo -e "${BLUE}   (This is the longer key, also starts with 'eyJ...')${NC}"
    echo -e "${RED}   ⚠️  Keep this SECRET - never commit to git!${NC}"
    read -r SERVICE_KEY
    
    if validate_key "$SERVICE_KEY"; then
        echo -e "${GREEN}✓ Key accepted${NC}"
        break
    else
        echo -e "${RED}❌ Key seems too short. Please check and try again${NC}"
    fi
done

# Optional: Analytics configuration
echo ""
echo -e "${YELLOW}4. Analytics Configuration (optional)${NC}"
echo "Press Enter to skip any of these:"

echo ""
echo -e "${BLUE}Google Analytics ID (e.g., G-XXXXXXXXXX):${NC}"
read -r GA_ID

echo ""
echo -e "${BLUE}Plausible Domain (e.g., zorrohq.com):${NC}"
read -r PLAUSIBLE_DOMAIN

# Create .env.production
echo ""
echo -e "${GREEN}📝 Creating .env.production...${NC}"

cat > .env.production << EOF
# Supabase Configuration
NEXT_PUBLIC_SUPABASE_URL=$SUPABASE_URL
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_OR_ANON_KEY=$ANON_KEY
SUPABASE_SERVICE_ROLE_KEY=$SERVICE_KEY

# Environment
NEXT_PUBLIC_ENVIRONMENT=production
EOF

# Add analytics if provided
if [ -n "$GA_ID" ]; then
    echo "" >> .env.production
    echo "# Analytics" >> .env.production
    echo "NEXT_PUBLIC_GA_ID=$GA_ID" >> .env.production
fi

if [ -n "$PLAUSIBLE_DOMAIN" ]; then
    echo "NEXT_PUBLIC_PLAUSIBLE_DOMAIN=$PLAUSIBLE_DOMAIN" >> .env.production
fi

echo -e "${GREEN}✓ .env.production created${NC}"

# Create .env.local for local testing
echo ""
echo -e "${YELLOW}Do you want to create .env.local for local testing? (y/n)${NC}"
read -r CREATE_LOCAL

if [ "$CREATE_LOCAL" = "y" ] || [ "$CREATE_LOCAL" = "Y" ]; then
    cp .env.production .env.local
    # Change environment to development
    sed -i '' 's/NEXT_PUBLIC_ENVIRONMENT=production/NEXT_PUBLIC_ENVIRONMENT=development/' .env.local 2>/dev/null || \
    sed -i 's/NEXT_PUBLIC_ENVIRONMENT=production/NEXT_PUBLIC_ENVIRONMENT=development/' .env.local
    echo -e "${GREEN}✓ .env.local created${NC}"
fi

# Test connection
echo ""
echo -e "${GREEN}🧪 Testing Supabase connection...${NC}"

# Simple test using curl
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" "$SUPABASE_URL/rest/v1/" \
    -H "apikey: $ANON_KEY" \
    -H "Authorization: Bearer $ANON_KEY")

if [ "$RESPONSE" = "200" ] || [ "$RESPONSE" = "404" ]; then
    echo -e "${GREEN}✅ Successfully connected to Supabase!${NC}"
else
    echo -e "${YELLOW}⚠️  Could not verify connection (HTTP $RESPONSE)${NC}"
    echo "This might be normal if the project is still initializing."
fi

# Summary
echo ""
echo -e "${MAGENTA}═══════════════════════════════════════${NC}"
echo -e "${GREEN}✅ Environment setup complete!${NC}"
echo ""
echo -e "${BLUE}Files created:${NC}"
echo "  • .env.production (for production deployment)"
if [ "$CREATE_LOCAL" = "y" ] || [ "$CREATE_LOCAL" = "Y" ]; then
    echo "  • .env.local (for local testing)"
fi
echo ""
echo -e "${YELLOW}⚠️  Security Reminder:${NC}"
echo "  • Never commit .env files to git"
echo "  • Keep your Service Role Key secret"
echo "  • Add *.env* to .gitignore"
echo ""
echo -e "${GREEN}Next steps:${NC}"
echo "  1. Run: npm run dev (to test locally)"
echo "  2. Run: ./scripts/deploy-vercel.sh (to deploy)"
echo ""