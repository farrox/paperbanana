# PaperBanana Quick Start Guide

## ✅ Setup Complete!

You now have a conda environment named `paperbanana` with Python 3.13 and all dependencies installed.

## 🔑 Next Steps

### 1. Get Your Free Google Gemini API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with any Google account (personal is fine for experimentation)
3. Click "Create API Key"
4. Copy the key

### 2. Add Your API Key

Edit the `.env` file in this directory and add your key:

```bash
GOOGLE_API_KEY=your-api-key-here
```

### 3. Try It Out!

Activate the environment and generate your first diagram:

```bash
# Activate the environment
conda activate paperbanana

# Generate a diagram from the sample input
paperbanana generate \
  --input examples/sample_inputs/transformer_method.txt \
  --caption "Overview of our encoder-decoder architecture"
```

### 4. Create Your Own Diagram

Create a text file describing your methodology:

```bash
cat > my_method.txt << 'EOF'
Our system uses a multi-agent pipeline with five specialized agents.
In Phase 1, the Retriever selects relevant examples, the Planner 
generates a detailed description, and the Stylist refines aesthetics.
In Phase 2, the Visualizer renders the image and the Critic evaluates
it, iterating up to 3 times for refinement.
EOF

paperbanana generate \
  --input my_method.txt \
  --caption "Multi-agent diagram generation pipeline"
```

## 📊 Generate Statistical Plots

```bash
# Create sample data
cat > data.json << 'EOF'
{
  "models": ["GPT-4", "Claude", "Gemini"],
  "accuracy": [0.92, 0.94, 0.91]
}
EOF

paperbanana plot \
  --data data.json \
  --intent "Bar chart comparing model accuracy"
```

## 🎯 Important Notes

- **No company data**: Only use this with non-confidential, experimental data
- **Free tier**: Google Gemini has generous free limits for experimentation
- **Output location**: Results are saved to `outputs/run_<timestamp>/`
- **Iterations**: Default is 3 refinement rounds (adjustable with `--iterations`)

## 🔧 Configuration

You can customize settings in `configs/config.yaml` or pass CLI flags:

```bash
paperbanana generate \
  --input method.txt \
  --caption "My diagram" \
  --iterations 5 \
  --vlm-model gemini-2.0-flash \
  --image-model gemini-3-pro-image-preview
```

## 📚 More Examples

Check out:
- `examples/generate_diagram.py` - Python API usage
- `examples/generate_plot.py` - Plot generation
- `examples/sample_inputs/` - Sample methodology texts

## 🆘 Troubleshooting

If you get SSL errors (common with corporate proxies), set in `.env`:
```
SKIP_SSL_VERIFICATION=true
```

## 🚀 Deactivate When Done

```bash
conda deactivate
```

## 📖 Full Documentation

See the main README.md for complete documentation on:
- Python API usage
- MCP server integration
- Evaluation tools
- Advanced configuration
