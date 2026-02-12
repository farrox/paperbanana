# PaperBanana Setup Guide

Complete guide to set up PaperBanana with AWS Bedrock on your local machine.

## Prerequisites

- Python 3.13+ with conda
- AWS account with Bedrock access
- macOS, Linux, or Windows

## Quick Start

### 1. Install Dependencies

```bash
# Create conda environment
conda create -n paperbanana python=3.13 -y
conda activate paperbanana

# Install PaperBanana with dependencies
pip install -e ".[dev,google]"
pip install boto3
```

### 2. Configure AWS Credentials

You need AWS credentials to use Bedrock. Choose one of these methods:

#### Option A: Create IAM User (Recommended for Personal Projects)

1. Go to AWS Console → IAM → Users
2. Click "Create user"
3. Username: `paperbanana-cli`
4. Uncheck "Provide user access to AWS Management Console"
5. Click "Next"
6. Select "Attach policies directly"
7. Search for and select: `AmazonBedrockFullAccess`
8. Click "Next" → "Create user"
9. Click on the user → "Security credentials" tab
10. Click "Create access key"
11. Select "Command Line Interface (CLI)"
12. Check the confirmation box → "Next"
13. Copy the Access Key ID and Secret Access Key

#### Option B: Use Existing AWS Credentials

If you already have AWS credentials configured (e.g., from AWS CLI), skip to step 3.

### 3. Set Up Credentials File

Create or edit `~/.aws/credentials`:

```bash
nano ~/.aws/credentials
```

Add your credentials:

```ini
[default]
aws_access_key_id = YOUR_ACCESS_KEY_ID
aws_secret_access_key = YOUR_SECRET_ACCESS_KEY
region = us-west-2
```

Save with: `Ctrl+X`, `Y`, `Enter`

### 4. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and configure for Bedrock:

```bash
# AWS Bedrock Configuration
AWS_REGION=us-west-2
AWS_PROFILE=default  # or your profile name

# SSL Configuration (set to true if behind corporate proxy)
SKIP_SSL_VERIFICATION=false
```

### 5. Verify Setup

Test AWS credentials:

```bash
aws sts get-caller-identity
```

You should see your AWS account information.

Test Bedrock access:

```bash
aws bedrock list-foundation-models --region us-west-2 --query 'modelSummaries[?contains(modelId, `claude`)].modelId' --output table
```

You should see a list of Claude models.

### 6. Generate Your First Diagram

```bash
conda activate paperbanana

paperbanana generate \
  --input examples/sample_inputs/transformer_method.txt \
  --caption "Transformer architecture diagram" \
  --config configs/bedrock_config.yaml \
  --iterations 1
```

Output will be saved to `outputs/run_TIMESTAMP/`

## Available Providers

### Google Gemini (Recommended)

- **VLM**: Gemini 1.5 Pro
- **Image Generation**: Google Imagen 3
- **Config**: `configs/config.yaml`
- **Setup**: Get API key from https://makersuite.google.com/app/apikey
- **Benefits**: Free tier available, no prompt length limits, best quality

### AWS Bedrock

- **VLM**: Claude 3.5 Sonnet v2 ✅ Works great
- **Image Generation**: Amazon Titan Image Generator G1 v2 ⚠️ Limited (see below)
- **Config**: `configs/bedrock_config.yaml`
- **Benefits**: Internal infrastructure, no external APIs

**⚠️ Important**: Titan Image Generator has a 512-character prompt limit, but PaperBanana generates 2000-3000 character descriptions. This causes significant quality degradation. See [docs/setup/BEDROCK_LIMITATIONS.md](docs/setup/BEDROCK_LIMITATIONS.md) for details and alternatives.

**Recommendation**: Use Bedrock Claude for VLM + Google Imagen for image generation, or use Google Gemini for both.

## Troubleshooting

### "InvalidClientTokenId" Error

Your AWS credentials are invalid or expired. Verify:

```bash
aws sts get-caller-identity
```

If this fails, recreate your access keys in IAM.

### "AccessDeniedException" for Bedrock

Your IAM user doesn't have Bedrock permissions. Attach the `AmazonBedrockFullAccess` policy to your user.

### "ValidationException" for Titan Image Generator

Bedrock models are auto-enabled on first use. Try invoking the model once:

```bash
python -c "
import boto3, json, base64
client = boto3.client('bedrock-runtime', region_name='us-west-2')
response = client.invoke_model(
    modelId='amazon.titan-image-generator-v2:0',
    body=json.dumps({
        'taskType': 'TEXT_IMAGE',
        'textToImageParams': {'text': 'test'},
        'imageGenerationConfig': {'numberOfImages': 1, 'height': 512, 'width': 512}
    })
)
print('✓ Titan enabled')
"
```

### SSL Certificate Errors

If behind a corporate proxy, set in `.env`:

```bash
SKIP_SSL_VERIFICATION=true
```

## Advanced Configuration

### Using Multiple AWS Profiles

If you have multiple AWS profiles, specify in `.env`:

```bash
AWS_PROFILE=my-profile-name
```

### Custom Model Configuration

Create a custom config file:

```yaml
vlm:
  provider: bedrock
  model: anthropic.claude-3-5-sonnet-20241022-v2:0

image:
  provider: bedrock_titan
  model: amazon.titan-image-generator-v2:0

pipeline:
  refinement_iterations: 3
```

Use with:

```bash
paperbanana generate --input method.txt --caption "My diagram" --config my_config.yaml
```

## Cost Estimates

### AWS Bedrock Pricing (as of 2024)

- **Claude 3.5 Sonnet**: ~$3 per 1M input tokens, ~$15 per 1M output tokens
- **Titan Image Generator**: ~$0.008 per image (512x512), ~$0.01 per image (1024x1024)

Typical diagram generation (3 iterations):
- ~10-15 Claude API calls
- ~3 image generations
- **Estimated cost**: $0.10 - $0.50 per diagram

### Google Gemini Pricing

- Free tier available with rate limits
- Paid tier: Check Google AI pricing

## Next Steps

- Read [QUICKSTART.md](QUICKSTART.md) for usage examples
- Check [README.md](README.md) for project overview
- See [docs/setup/BEDROCK_SETUP.md](docs/setup/BEDROCK_SETUP.md) for Bedrock-specific details
- Explore example inputs in `examples/sample_inputs/`
- Review generated outputs in `outputs/`

## Support

For issues or questions:
- Check existing documentation
- Review error messages carefully
- Verify AWS credentials and permissions
- Test with simple examples first
