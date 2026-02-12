#!/bin/bash
# Copy AWS credentials from remote desktop to local machine

REMOTE_HOST="dev-dsk-shahos-2a-6e6b368a.us-west-2.amazon.com"
REMOTE_CREDS="~/.aws/credentials"
REMOTE_CONFIG="~/.aws/config"
LOCAL_AWS_DIR="$HOME/.aws"

echo "=========================================="
echo "Copying AWS Credentials from Remote Desktop"
echo "=========================================="
echo ""
echo "Remote host: $REMOTE_HOST"
echo "Local AWS directory: $LOCAL_AWS_DIR"
echo ""

# Create local .aws directory if it doesn't exist
mkdir -p "$LOCAL_AWS_DIR"

# Copy credentials file
echo "Copying credentials file..."
scp "${REMOTE_HOST}:${REMOTE_CREDS}" "${LOCAL_AWS_DIR}/credentials"
if [ $? -eq 0 ]; then
    echo "✓ Credentials copied successfully"
else
    echo "✗ Failed to copy credentials"
    exit 1
fi

# Copy config file
echo "Copying config file..."
scp "${REMOTE_HOST}:${REMOTE_CONFIG}" "${LOCAL_AWS_DIR}/config"
if [ $? -eq 0 ]; then
    echo "✓ Config copied successfully"
else
    echo "⚠ Config file not found (this is optional)"
fi

echo ""
echo "=========================================="
echo "Verifying AWS Credentials"
echo "=========================================="
echo ""

# Test AWS credentials
aws sts get-caller-identity 2>/dev/null
if [ $? -eq 0 ]; then
    echo ""
    echo "✓ AWS credentials are working!"
else
    echo ""
    echo "⚠ AWS CLI test failed. You may need to:"
    echo "  1. Install AWS CLI: brew install awscli"
    echo "  2. Or the credentials might be expired"
fi

echo ""
echo "Done! You can now use Bedrock with PaperBanana."
