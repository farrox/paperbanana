# PaperBanana with Amazon Bedrock

> **Note**: For complete setup instructions, see [../../SETUP.md](../../SETUP.md)

## Overview

PaperBanana supports Amazon Bedrock for diagram generation:

- **VLM Provider**: Claude 3.5 Sonnet v2 for planning, styling, and critique
- **Image Provider**: Amazon Titan Image Generator G1 v2 for diagram generation

## Quick Setup

### 1. AWS Credentials

You need AWS credentials with Bedrock access:

See [../../SETUP.md](../../SETUP.md) for detailed credential setup instructions.

Quick method - create IAM user with access keys:

1. AWS Console → IAM → Users → Create user
2. Attach `AmazonBedrockFullAccess` policy
3. Create access key for CLI
4. Add to `~/.aws/credentials`:

```ini
[default]
aws_access_key_id = YOUR_ACCESS_KEY_ID
aws_secret_access_key = YOUR_SECRET_ACCESS_KEY
region = us-west-2
```

### 2. Test Connection

After setting up credentials:

```bash
conda activate paperbanana
python test_bedrock.py
```

This will test both:
1. Claude 3.5 Sonnet (VLM for text generation)
2. Titan Image Generator (for diagram generation)

### 3. Generate Diagrams

Once credentials are working:

```bash
conda activate paperbanana

paperbanana generate \
  --input test_method.txt \
  --caption "Simple architecture diagram" \
  --config configs/bedrock_config.yaml \
  --iterations 1
```

Or use CLI flags directly:

```bash
paperbanana generate \
  --input test_method.txt \
  --caption "Simple architecture" \
  --vlm-provider bedrock \
  --vlm-model anthropic.claude-3-5-sonnet-20241022-v2:0 \
  --image-provider bedrock_titan \
  --image-model amazon.titan-image-generator-v2:0 \
  --iterations 1
```

## 📋 Available Bedrock Models

### Claude Models (VLM)
- `anthropic.claude-3-5-sonnet-20241022-v2:0` - Claude 3.5 Sonnet v2 (recommended)
- `anthropic.claude-3-5-sonnet-20240620-v1:0` - Claude 3.5 Sonnet v1
- `anthropic.claude-3-opus-20240229-v1:0` - Claude 3 Opus
- `anthropic.claude-3-haiku-20240307-v1:0` - Claude 3 Haiku

### Titan Image Models
- `amazon.titan-image-generator-v2:0` - Titan Image Generator G1 v2 (recommended)
- `amazon.titan-image-generator-v1` - Titan Image Generator G1 v1

### Stable Diffusion (Alternative)
- `stability.stable-diffusion-xl-v1` - Stable Diffusion XL

## 🔧 Configuration Files

### Using Bedrock Config
```bash
paperbanana generate \
  --input method.txt \
  --caption "My diagram" \
  --config configs/bedrock_config.yaml
```

### Custom Config
Create your own YAML config:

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

## 💰 Cost Considerations

Bedrock pricing (as of 2024):
- **Claude 3.5 Sonnet**: ~$3 per 1M input tokens, ~$15 per 1M output tokens
- **Titan Image Generator**: ~$0.008 per image (512x512), ~$0.01 per image (1024x1024)

A typical diagram generation with 3 iterations:
- ~10-15 Claude API calls (retrieval, planning, styling, critique)
- ~3 image generations
- Estimated cost: $0.10 - $0.50 per diagram

## 🚨 Troubleshooting

### "ExpiredTokenException"
Your AWS credentials are expired. Refresh using Midway or Isengard.

### "AccessDeniedException"
You don't have permission to use Bedrock. Request access through your AWS account admin.

### "ValidationException: The provided model identifier is invalid"
The model isn't available in your region. Try `us-west-2` or `us-east-1`.

### "ThrottlingException"
You're hitting rate limits. Wait a moment and try again, or request a quota increase.

## 📚 Benefits of Using Bedrock

✅ **Internal Infrastructure**: Stays within Amazon's network
✅ **No External APIs**: No dependency on Google services
✅ **Better Security**: Data doesn't leave Amazon
✅ **Cost Control**: Pay-per-use with your AWS account
✅ **Higher Quotas**: No free-tier limitations
✅ **Multiple Models**: Choose between Claude, Titan, Stable Diffusion

## 🔄 Switching Between Providers

You can easily switch between Google Gemini and Bedrock:

```bash
# Use Gemini (external, free tier)
paperbanana generate --input method.txt --caption "Test"

# Use Bedrock (internal, paid)
paperbanana generate --input method.txt --caption "Test" --config configs/bedrock_config.yaml
```

## 📖 Next Steps

1. Refresh your AWS credentials
2. Run `python test_bedrock.py` to verify connectivity
3. Generate your first diagram with Bedrock
4. Compare results between Gemini and Bedrock providers
