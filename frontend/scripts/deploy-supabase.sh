#!/bin/bash

# Supabase Deployment Script
# Handles database migrations and project linking

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Supabase Deployment Script${NC}"
echo "================================"

# Check if Supabase CLI is installed
if ! command -v supabase &> /dev/null; then
    echo -e "${RED}❌ Supabase CLI is not installed${NC}"
    echo "Install it with: brew install supabase/tap/supabase"
    exit 1
fi

# Get project reference
if [ -z "$1" ]; then
    echo -e "${YELLOW}Enter your Supabase project reference:${NC}"
    echo "This is the part in your URL: https://[PROJECT-REF].supabase.co"
    read -r PROJECT_REF
else
    PROJECT_REF=$1
fi

if [ -z "$PROJECT_REF" ]; then
    echo -e "${RED}❌ Project reference is required${NC}"
    exit 1
fi

echo -e "${GREEN}📎 Linking to Supabase project: $PROJECT_REF${NC}"

# Check if already linked
if [ -f "supabase/.temp/project-ref" ]; then
    CURRENT_REF=$(cat supabase/.temp/project-ref)
    if [ "$CURRENT_REF" = "$PROJECT_REF" ]; then
        echo -e "${GREEN}✓ Already linked to project${NC}"
    else
        echo -e "${YELLOW}⚠️  Currently linked to different project: $CURRENT_REF${NC}"
        echo "Relinking to: $PROJECT_REF"
        supabase unlink
        supabase link --project-ref "$PROJECT_REF"
    fi
else
    # Link to project
    supabase link --project-ref "$PROJECT_REF"
fi

# Check migration status
echo ""
echo -e "${GREEN}📋 Checking migration status...${NC}"
supabase migration list --linked || true

# Show diff
echo ""
echo -e "${GREEN}🔍 Checking for pending migrations...${NC}"
DIFF_OUTPUT=$(supabase db diff 2>&1)

if echo "$DIFF_OUTPUT" | grep -q "No schema changes found"; then
    echo -e "${GREEN}✓ Database is up to date${NC}"
else
    echo -e "${YELLOW}📝 Pending changes found:${NC}"
    echo "$DIFF_OUTPUT"
    
    echo ""
    echo -e "${YELLOW}Do you want to apply these migrations? (y/n)${NC}"
    read -r CONFIRM
    
    if [ "$CONFIRM" = "y" ] || [ "$CONFIRM" = "Y" ]; then
        echo -e "${GREEN}🚀 Pushing migrations to production...${NC}"
        supabase db push
        echo -e "${GREEN}✓ Migrations applied successfully${NC}"
    else
        echo -e "${YELLOW}⏭️  Skipping migration push${NC}"
    fi
fi

# Verify final status
echo ""
echo -e "${GREEN}📊 Final migration status:${NC}"
supabase migration list --linked || true

echo ""
echo -e "${GREEN}✅ Supabase deployment complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Copy your Supabase credentials from the dashboard"
echo "2. Run: ./scripts/setup-env.sh"
echo "3. Run: ./scripts/deploy-vercel.sh"