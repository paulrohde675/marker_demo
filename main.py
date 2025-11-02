"""
Marker PDF Demo with VLM Support

This demo shows how to parse PDFs using marker-pdf with Vision Language Model (VLM) support.
Marker can use various LLM services including Gemini API, Ollama, or Google Vertex.
"""

from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict
from marker.output import text_from_rendered
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Configuration
PDF_PATH = "example.pdf"  # Change this to your PDF path
OUTPUT_DIR = "output"  # Directory for extracted images and output files

# Option 1: Google AI Studio API (recommended for easiest setup)
# Get free API key from: https://aistudio.google.com/app/apikey
# Set your Gemini API key as environment variable:
# os.environ["GEMINI_API_KEY"] = "your-api-key-here"

# Option 2: Google Vertex AI (enterprise/GCP users)
# Requires GCP project and authentication:
# os.environ["GOOGLE_CLOUD_PROJECT"] = "your-gcp-project-id"
# os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"
# Run: gcloud auth application-default login
# Note: If BOTH are set, Vertex AI takes precedence

# Option 3: Ollama (local setup, no cloud needed)
# Make sure Ollama is running and you have a vision model like llama3.2-vision
# No API key needed for local Ollama


def parse_pdf_with_vlm(pdf_path: str, use_gemini: bool = True, use_ollama: bool = False, use_vertex: bool = False, enable_vlm: bool = True, describe_images: bool = False):
    """
    Parse a PDF with optional VLM support using marker-pdf.
    
    Args:
        pdf_path: Path to the PDF file
        use_gemini: Use Gemini via Google AI Studio (requires GEMINI_API_KEY env var)
        use_ollama: Use Ollama instead (requires local Ollama running)
        use_vertex: Use Google Vertex AI (requires GOOGLE_CLOUD_PROJECT and gcloud auth)
        enable_vlm: Enable VLM processing (slower but more accurate). Set to False for faster processing.
        describe_images: If True, replace images with VLM-generated descriptions in markdown (requires enable_vlm=True)
    
    Note:
        VLM mode (enable_vlm=True) is significantly slower due to API calls but provides:
        - Better table extraction and formatting
        - Inline math support
        - Form field extraction
        - Image descriptions (if describe_images=True)
        
        For fast processing, set enable_vlm=False (still uses local ML models for good accuracy)
        
        Image handling:
        - describe_images=False: Extracts images as files (default)
        - describe_images=True: Replaces images with VLM descriptions in markdown (no image files saved)
    """
    # Check if PDF exists
    if not Path(pdf_path).exists():
        print(f"Error: PDF file not found: {pdf_path}")
        print("Please provide a valid PDF path.")
        return None, None
    
    print(f"Loading Marker models...")
    # Initialize the model dictionary - these models run locally
    artifact_dict = create_model_dict()
    
    print(f"Parsing PDF: {pdf_path}")
    
    # Configure LLM service and config separately
    llm_service = None
    config = {}
    
    # Check if VLM is disabled for faster processing
    if not enable_vlm:
        print("VLM mode DISABLED - Using fast local processing only")
        config = {"use_llm": False, "disable_image_extraction": False}
        llm_service = None
    elif use_ollama:
        # Use Ollama for local VLM processing
        llm_service = "marker.services.ollama.OllamaService"
        config = {
            "use_llm": True,
            "llm_model": "llama3.2-vision",
            "ollama_model_name": "llama3.2-vision",
            "disable_image_extraction": describe_images  # Replace images with descriptions if enabled
        }
        print(f"Using Ollama for VLM processing (local)")
        if describe_images:
            print("  → Images will be replaced with VLM descriptions")
    elif use_vertex:
        # Use Google Vertex AI
        llm_service = "marker.services.gemini.GoogleVertexService"
        
        # Get project from environment
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
        
        if not project_id:
            print("ERROR: GOOGLE_CLOUD_PROJECT not set. Please set it in your environment.")
            return None, None
        
        config = {
            "use_llm": True,
            "llm_model": "gemini-2.5-flash",
            "gemini_model_name": "gemini-2.5-flash",
            "vertex_project": project_id,
            "vertex_location": location,
            "disable_image_extraction": describe_images  # Replace images with descriptions if enabled
        }
        print(f"Using Google Vertex AI for VLM processing (Project: {project_id}, Location: {location})")
        if describe_images:
            print("  → Images will be replaced with VLM descriptions")
    elif use_gemini:
        # Use Gemini via Google AI Studio (default)
        llm_service = "marker.services.gemini.GoogleGeminiService"
        
        # Get API key from environment
        gemini_key = os.getenv("GEMINI_API_KEY")
        if not gemini_key:
            print("ERROR: GEMINI_API_KEY not set. Please set it in your .env file.")
            return None, None
        
        config = {
            "use_llm": True,
            "llm_model": "gemini-2.5-flash",
            "gemini_api_key": gemini_key,  # Pass API key in config
            "gemini_model_name": "gemini-2.5-flash",  # Model name for the service
            "disable_image_extraction": describe_images  # Replace images with descriptions if enabled
        }
        print("Using Gemini API (Google AI Studio) for VLM processing")
        if describe_images:
            print("  → Images will be replaced with VLM descriptions (no image files will be saved)")
    
    # Convert PDF with VLM support
    try:
        # Initialize converter with models, LLM service class, and config
        converter = PdfConverter(
            artifact_dict=artifact_dict,
            llm_service=llm_service,
            config=config
        )
        
        # Convert the PDF
        print("Converting PDF...")
        rendered = converter(pdf_path)
        
        # Extract text, metadata, and images from the rendered output
        markdown_text, metadata, images = text_from_rendered(rendered)
        
        print("\n" + "="*60)
        print("PDF Parsing Complete!")
        print("="*60)
        print(f"\nMarkdown Output ({len(markdown_text)} characters):")
        print("-"*60)
        print(markdown_text[:500] + "..." if len(markdown_text) > 500 else markdown_text)
        print("-"*60)
        
        # Save markdown to file
        output_path = Path(OUTPUT_DIR)
        output_path.mkdir(exist_ok=True)
        
        pdf_name = Path(pdf_path).stem
        markdown_file = output_path / f"{pdf_name}.md"
        
        with open(markdown_file, "w", encoding="utf-8") as f:
            f.write(markdown_text)
        
        print(f"\nMarkdown saved to: {markdown_file}")
        
        # Save extracted images (only if not using image descriptions)
        if images and not describe_images:
            print(f"\nExtracted {len(images)} images:")
            for idx, (img_name, img) in enumerate(images.items()):
                img_path = output_path / img_name
                img.save(img_path)
                print(f"  - {img_path}")
        elif describe_images:
            print("\nImages replaced with VLM descriptions in markdown (no image files saved)")
        
        print(f"\nMetadata: {metadata}")
        
        return markdown_text, metadata
        
    except Exception as e:
        print(f"Error parsing PDF: {e}")
        import traceback
        traceback.print_exc()
        return None, None


if __name__ == "__main__":
 
    load_dotenv()
    PDF_PATH = "attention_is_all_you_need.pdf"
 
    # Determine which service to use based on environment variables
    use_ollama = os.getenv("USE_OLLAMA", "false").lower() == "true"
    use_vertex = os.getenv("USE_VERTEX", "false").lower() == "true"
    use_gemini = not (use_ollama or use_vertex)  # Default to Gemini AI Studio
    
    # VLM mode toggle - set to False for MUCH faster processing (but less accurate)
    enable_vlm = os.getenv("ENABLE_VLM", "true").lower() == "true"
    
    # Image description mode - replace images with VLM descriptions
    describe_images = os.getenv("DESCRIBE_IMAGES", "false").lower() == "true"
    
    # Determine service name for display
    if not enable_vlm:
        service_name = "Disabled (Fast Mode)"
    elif use_ollama:
        service_name = "Ollama (Local)"
    elif use_vertex:
        service_name = "Google Vertex AI"
    else:
        service_name = "Gemini API (Google AI Studio)"
    
    print("Marker PDF Parser")
    print("="*60)
    print(f"PDF: {PDF_PATH}")
    print(f"VLM Service: {service_name}")
    print(f"VLM Mode: {'ENABLED (Slower, More Accurate)' if enable_vlm else 'DISABLED (Faster, Good Accuracy)'}")
    print(f"Image Mode: {'VLM Descriptions' if describe_images else 'Extract Files'}")
    print("="*60)
    
    if enable_vlm:
        print("\n⚠️  VLM mode is SLOW - expect several minutes for large PDFs")
        print("   To speed up, set ENABLE_VLM=false in your .env file")
        if describe_images:
            print("\n🖼️  Image description mode ENABLED - images will be replaced with VLM descriptions")
            print("   This adds extra VLM API calls but provides text descriptions of all images\n")
    else:
        print("\n⚡ Fast mode - uses local ML models only (no API calls)\n")
        if describe_images:
            print("⚠️  WARNING: DESCRIBE_IMAGES requires ENABLE_VLM=true. Images will be extracted as files.\n")
            describe_images = False  # Override since VLM is required
    
    parse_pdf_with_vlm(PDF_PATH, use_gemini=use_gemini, use_ollama=use_ollama, use_vertex=use_vertex, enable_vlm=enable_vlm, describe_images=describe_images)