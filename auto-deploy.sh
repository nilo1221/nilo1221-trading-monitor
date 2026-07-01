#!/bin/bash

# Auto Deploy Script for Trading Monitor
# This script automates git operations and deployment

set -e

# Configuration
REPO_NAME="trading-monitor"
GITHUB_USERNAME="${GITHUB_USERNAME:-your-username}"
REPO_URL="https://github.com/${GITHUB_USERNAME}/${REPO_NAME}.git"
BRANCH="main"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Starting Auto Deploy Process${NC}"

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo -e "${RED}❌ Git not initialized. Initializing...${NC}"
    git init
fi

# Add all changes
echo -e "${BLUE}📝 Adding all changes to git...${NC}"
git add .

# Check if there are changes to commit
if git diff --cached --quiet; then
    echo -e "${GREEN}✅ No changes to commit${NC}"
else
    # Generate commit message with timestamp
    TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S")
    COMMIT_MESSAGE="Auto deploy: ${TIMESTAMP}"
    
    echo -e "${BLUE}💾 Committing changes...${NC}"
    git commit -m "$COMMIT_MESSAGE"
fi

# Check if remote exists
if ! git remote get-url origin > /dev/null 2>&1; then
    echo -e "${BLUE}🔗 Adding remote repository...${NC}"
    git remote add origin "$REPO_URL"
    
    echo -e "${RED}⚠️  Please set your GitHub username:${NC}"
    echo "export GITHUB_USERNAME=your-username"
    echo "Or edit this script and set GITHUB_USERNAME variable"
    exit 1
fi

# Push to GitHub
echo -e "${BLUE}📤 Pushing to GitHub...${NC}"
git push -u origin "$BRANCH" || git push origin "$BRANCH"

echo -e "${GREEN}✅ Auto deploy completed successfully!${NC}"
echo -e "${BLUE}🔗 Repository: ${REPO_URL}${NC}"
