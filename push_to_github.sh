#!/bin/bash

echo "================================================"
echo "    Push CUA-QLU to GitHub"
echo "================================================"
echo ""

REPO_NAME="kmurad-qlu/cua-qlu"
REPO_URL="https://github.com/$REPO_NAME.git"

echo "Target repository: $REPO_NAME"
echo ""

# Check if repository exists on GitHub
echo "Checking if GitHub repository exists..."
if git ls-remote "$REPO_URL" >/dev/null 2>&1; then
    echo "✓ Repository exists on GitHub"
    echo ""
else
    echo "❌ Repository does not exist on GitHub yet!"
    echo ""
    echo "Please create the repository first:"
    echo ""
    echo "  1. Go to: https://github.com/new"
    echo "  2. Repository name: cua-qlu"
    echo "  3. Owner: kmurad-qlu"
    echo "  4. Description: Edge browser automation with Google Gemini AI"
    echo "  5. Choose: Public or Private"
    echo "  6. ❌ DO NOT initialize with README (we already have one)"
    echo "  7. Click 'Create repository'"
    echo ""
    read -p "Press Enter after you've created the repository..."
    echo ""
fi

# Check git status
echo "Checking git status..."
if [[ -n $(git status -s) ]]; then
    echo "⚠️  You have uncommitted changes!"
    git status -s
    echo ""
    read -p "Do you want to commit them now? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git add -A
        read -p "Enter commit message: " commit_msg
        git commit -m "$commit_msg"
    else
        echo "Skipping commit. Only committed changes will be pushed."
    fi
fi
echo ""

# Show what will be pushed
echo "================================================"
echo "Ready to push to: $REPO_NAME"
echo "================================================"
echo ""
echo "Recent commits:"
git log --oneline -5
echo ""

read -p "Push to GitHub now? (y/n) " -n 1 -r
echo ""
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Aborted. Nothing was pushed."
    exit 0
fi

# Push to GitHub
echo ""
echo "Pushing to $REPO_NAME..."
echo ""

if git push myrepo main; then
    echo ""
    echo "================================================"
    echo "✅ Successfully pushed to GitHub!"
    echo "================================================"
    echo ""
    echo "Your repository is now available at:"
    echo "  https://github.com/$REPO_NAME"
    echo ""
    echo "View it online:"
    echo "  https://github.com/$REPO_NAME"
    echo ""
    echo "Clone command for others:"
    echo "  git clone $REPO_URL"
    echo ""
else
    echo ""
    echo "================================================"
    echo "❌ Push failed!"
    echo "================================================"
    echo ""
    echo "Common issues:"
    echo ""
    echo "1. Repository doesn't exist"
    echo "   → Create it at: https://github.com/new"
    echo ""
    echo "2. Authentication failed"
    echo "   → You may need to set up authentication:"
    echo "   → Generate a Personal Access Token at:"
    echo "     https://github.com/settings/tokens"
    echo "   → Then use: git push https://USERNAME:TOKEN@github.com/$REPO_NAME.git main"
    echo ""
    echo "3. Permission denied"
    echo "   → Make sure you have write access to $REPO_NAME"
    echo ""
    echo "4. Repository is not empty"
    echo "   → If you initialized with README, you may need to pull first:"
    echo "     git pull myrepo main --allow-unrelated-histories"
    echo "     git push myrepo main"
    echo ""
fi

