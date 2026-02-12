# AWS Bedrock Limitations for PaperBanana

## Titan Image Generator Constraints

Amazon Titan Image Generator G1 v2 has limitations that affect PaperBanana's diagram generation:

### 1. Prompt Length Limit: 512 Characters

**Issue**: PaperBanana generates detailed diagram descriptions (typically 2000-3000 characters) to ensure high-quality, accurate diagrams. Titan's 512-character limit forces severe truncation, losing critical details.

**Impact**:
- Generated diagrams may be incomplete or inaccurate
- Complex architectural diagrams cannot be properly described
- Fine details and styling instructions are lost

### 2. Image Dimension Limit: 1408x1408

**Issue**: PaperBanana requests 1792x1024 for wide diagrams. Titan's max is 1408x1408.

**Impact**:
- Diagrams are automatically resized to 1408x1024
- May affect aspect ratio and layout

## Recommendations

### Option 1: Use Google Imagen (Recommended)

Google Imagen 3 has no practical prompt length limit and produces better results for complex diagrams:

```bash
# Use default config with Gemini + Imagen
paperbanana generate \
  --input your_method.txt \
  --caption "Your diagram"
```

**Setup**:
1. Get free API key from https://makersuite.google.com/app/apikey
2. Add to `.env`: `GOOGLE_API_KEY=your-key`

### Option 2: Use Bedrock with Stable Diffusion

Stable Diffusion on Bedrock has higher limits:

```yaml
# configs/bedrock_sd_config.yaml
vlm:
  provider: bedrock
  model: anthropic.claude-3-5-sonnet-20241022-v2:0

image:
  provider: bedrock_sd  # Use Stable Diffusion instead
  model: stability.stable-diffusion-xl-v1

pipeline:
  refinement_iterations: 3
```

### Option 3: Simplify Prompts for Titan

If you must use Titan, reduce iteration count and accept simpler diagrams:

```bash
paperbanana generate \
  --input your_method.txt \
  --caption "Simple diagram" \
  --config configs/bedrock_config.yaml \
  --iterations 1  # Fewer iterations = simpler prompts
```

## Test Results

✅ **Claude 3.5 Sonnet**: Works perfectly for planning and styling
✅ **Titan with simple prompts**: Works for basic diagrams
❌ **Titan with PaperBanana**: Prompt truncation causes quality issues

## Conclusion

For best results with PaperBanana:
1. **Recommended**: Use Google Gemini + Imagen (free tier available)
2. **Alternative**: Use Bedrock Claude + Stable Diffusion
3. **Not Recommended**: Bedrock Claude + Titan (prompt length limitations)

AWS Bedrock is excellent for the VLM component (Claude), but Titan Image Generator's constraints make it unsuitable for PaperBanana's detailed diagram generation workflow.
