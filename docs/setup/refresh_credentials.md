# AWS Credentials Refresh Guide

> **Note**: For initial setup, see [../../SETUP.md](../../SETUP.md)

This guide is for refreshing expired AWS credentials when using temporary credentials from Amazon's internal systems.

## When Do You Need This?

If you're using temporary AWS credentials (with `aws_session_token`) from Midway/Isengard, they expire periodically. You'll see errors like:

- `InvalidClientTokenId`
- `ExpiredTokenException`

## For Amazon Employees Using Temporary Credentials

### Option 1: Use Permanent Access Keys (Recommended)

Instead of temporary credentials, create permanent IAM user access keys. See [SETUP.md](SETUP.md) for instructions.

### Option 2: Refresh Temporary Credentials

If you must use temporary credentials:

#### Step 1: SSH to Your Remote Desktop

```bash
ssh dev-dsk-shahos-2a-6e6b368a.us-west-2.amazon.com
```

#### Step 2: Refresh Credentials on Remote Desktop

On your remote desktop, run one of these commands:

### Option A: Using Midway (Most Common)
```bash
midway
```

### Option B: Using Mwinit with OTP
```bash
mwinit -o
```

This will prompt you for your OTP code from your authenticator app.

### Option C: Using Isengard CLI
```bash
# If you have isengard CLI installed
isengard credentials refresh
```

#### Step 3: Verify Credentials Work on Remote

```bash
aws sts get-caller-identity
```

You should see your AWS account info without errors.

#### Step 4: Copy Fresh Credentials to Local Machine

Exit from remote desktop (Ctrl+D or `exit`), then run:

```bash
./copy_aws_credentials.sh
```

#### Step 5: Test Bedrock on Local Machine

```bash
conda activate paperbanana
python test_bedrock.py
```

### Option 3: Run PaperBanana on Remote Desktop

If copying credentials is problematic, you can run PaperBanana directly on your remote desktop:

### 1. SSH to Remote Desktop
```bash
ssh dev-dsk-shahos-2a-6e6b368a.us-west-2.amazon.com
```

### 2. Clone PaperBanana on Remote
```bash
cd ~
git clone <your-paperbanana-repo-or-copy-files>
cd paperbanana
```

### 3. Set Up Conda Environment on Remote
```bash
conda create -n paperbanana python=3.13 -y
conda activate paperbanana
pip install -e ".[dev,google]"
pip install boto3
```

### 4. Configure for Bedrock
```bash
# Edit .env file - no need for Google API key
cat > .env << 'EOF'
AWS_REGION=us-west-2
SKIP_SSL_VERIFICATION=false
EOF
```

### 5. Generate Diagrams on Remote
```bash
paperbanana generate \
  --input test_method.txt \
  --caption "Architecture diagram" \
  --config configs/bedrock_config.yaml \
  --iterations 1
```

### 6. Copy Results Back to Local
```bash
# On your local machine
scp -r dev-dsk-shahos-2a-6e6b368a.us-west-2.amazon.com:~/paperbanana/outputs ./outputs_from_remote
```

## Troubleshooting

### "InvalidClientTokenId" or "ExpiredTokenException"
Your credentials are expired. Go back to Step 2 and refresh them.

### "AccessDeniedException"
You don't have Bedrock access. Request it through:
- Your AWS account admin
- Or via Isengard permissions

### Can't SSH to Remote Desktop
Check if your remote desktop is running:
```bash
ping dev-dsk-shahos-2a-6e6b368a.us-west-2.amazon.com
```

## Quick Test Command

Once credentials are fresh, test everything:

```bash
# Test AWS credentials
aws sts get-caller-identity

# Test Bedrock access
aws bedrock list-foundation-models --region us-west-2 | grep -i claude

# Test PaperBanana with Bedrock
conda activate paperbanana
python test_bedrock.py
```
