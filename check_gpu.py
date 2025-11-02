"""Check PyTorch and GPU availability"""
import torch

print("="*60)
print("PyTorch GPU Check")
print("="*60)
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"CUDA version: {torch.version.cuda}")
    print(f"Number of GPUs: {torch.cuda.device_count()}")
    print(f"Current GPU: {torch.cuda.get_device_name(0)}")
    print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
    print("\nGPU acceleration is AVAILABLE and READY!")
else:
    print("\nCUDA not available - using CPU only")
    print("You may need to reinstall PyTorch with CUDA support")
print("="*60)

