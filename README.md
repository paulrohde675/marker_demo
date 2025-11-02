# Marker PDF Demo with VLM Support

This demo demonstrates how to use [marker-pdf](https://pypi.org/project/marker-pdf/) to parse PDFs with Vision Language Model (VLM) support for enhanced accuracy.

## Features

- ✅ PDF to Markdown conversion with high accuracy
- ✅ VLM support for better table extraction and formatting
- ✅ Multiple LLM service options (Gemini API, Ollama, Google Vertex)
- ✅ Automatic image extraction or VLM-generated descriptions
- ✅ Handles tables, forms, equations, and inline math

## Installation

1. Install dependencies:
```bash
pip install -e .
```

Or install marker-pdf directly:
```bash
pip install marker-pdf
```

For full support (DOCX, XLSX, PPTX, etc.):
```bash
pip install marker-pdf[full]
```

## Setup

### Option 1: Google AI Studio API (Recommended - Easiest) ✅

**Best for:** Individual developers, testing, free tier access

1. Get your free Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Set the environment variable:
   - **Windows PowerShell:**
     ```powershell
     $env:GEMINI_API_KEY="your-api-key-here"
     ```
   - **Windows CMD:**
     ```cmd
     set GEMINI_API_KEY=your-api-key-here
     ```
   - **Linux/Mac:**
     ```bash
     export GEMINI_API_KEY="your-api-key-here"
     ```
3. Run the script (it will auto-detect the API key)

### Option 2: Google Vertex AI (Enterprise/GCP Users)

**Best for:** Enterprise, production deployments, existing GCP infrastructure

1. Install [Google Cloud SDK](https://cloud.google.com/sdk/docs/install)
2. Authenticate with your GCP account:
   ```bash
   gcloud auth application-default login
   ```
3. Set environment variables:
   - **Windows PowerShell:**
     ```powershell
     $env:GOOGLE_CLOUD_PROJECT="your-gcp-project-id"
     $env:GOOGLE_CLOUD_LOCATION="us-central1"
     $env:USE_VERTEX="true"
     ```
   - **Linux/Mac:**
     ```bash
     export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"
     export GOOGLE_CLOUD_LOCATION="us-central1"
     export USE_VERTEX="true"
     ```
4. Run the script

**Note:** Vertex AI provides enterprise features like VPC-SC, audit logs, and SLA guarantees.

### Option 3: Ollama (Local - No API Key Needed)

1. Install [Ollama](https://ollama.ai/)
2. Pull a vision-capable model:
   ```bash
   ollama pull llama3.2-vision
   ```
3. Run with Ollama:
   ```powershell
   $env:USE_OLLAMA="true"
   python main.py
   ```


## Usage

### Basic Usage

Edit `PDF_PATH` in `main.py` to point to your PDF file, then run:
```bash
python main.py
```

### Example with the included PDF

```bash
python main.py
```

The script will:
1. Load Marker's local models using `create_model_dict()`
2. Initialize `PdfConverter` with VLM support
3. Parse the PDF with VLM enhancement
4. Save markdown output to `output/document.md`
5. Extract and save images to the output directory

## VLM Benefits vs Speed Trade-off ⚡

### VLM Mode ENABLED (Slower but More Accurate)
When `use_llm=True` is enabled, Marker uses VLM to:
- ✅ Merge tables across pages
- ✅ Format tables properly  
- ✅ Handle inline math expressions
- ✅ Extract values from forms
- ✅ Generate descriptions for images
- ✅ Improve overall accuracy

**⚠️ WARNING: VLM mode is SLOW!**
- Makes multiple API calls to Gemini/VLM service
- Large PDFs can take **several minutes to hours**
- Example: 12MB PDF can take 15+ minutes with VLM

### VLM Mode DISABLED (Fast)
When `use_llm=False`:
- ⚡ **10-100x faster** - processes in seconds instead of minutes
- Still uses local ML models (LayoutLM, etc.)
- Good accuracy for most documents
- No API calls or costs

### How to Toggle

**For FAST processing, add to your `.env` file:**
```env
ENABLE_VLM=false
```

**For ACCURATE processing (default):**
```env
ENABLE_VLM=true
```

**Recommendation:** Start with VLM disabled for speed, only enable if you need the extra accuracy.

## Image Handling Options 🖼️

Marker-pdf provides two ways to handle images in PDFs:

### Option 1: Extract Images as Files (Default)
Images are saved as separate files in the output directory:
```env
DESCRIBE_IMAGES=false  # or omit this line
```
- ✅ Preserves original image quality
- ✅ Images can be viewed separately
- ✅ Standard markdown with image links

### Option 2: VLM Image Descriptions (Requires VLM)
Images are replaced with VLM-generated text descriptions:
```env
ENABLE_VLM=true
DESCRIBE_IMAGES=true
```
- 📝 Text descriptions of all images in markdown
- 🔍 Great for understanding image content
- ⚠️ Slower (additional VLM API calls per image)
- ⚠️ No image files saved

**Example output with DESCRIBE_IMAGES=true:**
Instead of `![image](image_001.png)`, you get:
```
[Image description: A flowchart showing the authentication process with three main steps: user login, token validation, and access grant...]
```

## Configuration

Edit `main.py` to customize:
- `PDF_PATH`: Default PDF file path
- `OUTPUT_DIR`: Output directory for results
- `config["llm_model_name"]`: VLM model to use (default: `gemini-2.5-flash`)
- `config["use_llm"]`: Enable/disable VLM enhancement (default: `True` when using Gemini or Ollama)

## API Details

The demo uses the updated marker-pdf API:
- `PdfConverter` class from `marker.converters.pdf` for PDF conversion
- `create_model_dict()` from `marker.models` to initialize models
- `text_from_rendered()` from `marker.output` to extract text, metadata, and images

## Supported Models

### Google AI Studio / Vertex AI
- `gemini-2.5-flash` (default, fast and accurate) ⚡
- `gemini-2.0-flash` (fast)
- `gemini-2.5-pro` (most accurate, slower)
- `gemini-pro-vision` (vision-focused)

### Ollama
- `llama3.2-vision` (recommended)
- Any other vision-capable model

## Google AI Studio vs Vertex AI

| Feature | Google AI Studio | Vertex AI |
|---------|-----------------|-----------|
| **Setup** | Simple API key | GCP project + gcloud auth |
| **Best For** | Development, testing | Production, enterprise |
| **Free Tier** | Yes | No (GCP pricing) |
| **Rate Limits** | Higher limits | Enterprise limits |
| **Features** | Basic API | VPC-SC, audit logs, SLA |
| **Environment Variable** | `GEMINI_API_KEY` | `GOOGLE_CLOUD_PROJECT` |

**Recommendation:** Start with Google AI Studio for simplicity, migrate to Vertex AI for production.

## Resources

- [marker-pdf PyPI](https://pypi.org/project/marker-pdf/)
- [Marker GitHub](https://github.com/VikParuchuri/marker)
