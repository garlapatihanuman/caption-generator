from transformers import pipeline
from PIL import Image
import requests
from io import BytesIO

# Load model
print("Loading model...")
captioner = pipeline("image-text-to-text", model="Salesforce/blip-image-captioning-base")

# Load image
print("Loading image...")
url = "https://raw.githubusercontent.com/salesforce/BLIP/main/demo.jpg"
response = requests.get(url)
image = Image.open(BytesIO(response.content)).convert("RGB")

# Generate caption
print("Generating caption...")
try:
    # Try the original way
    result = captioner(image)
    print("Success (original way):", result)
except Exception as e:
    print("Failed (original way):", e)
    
    # Try with keyword argument
    try:
        print("Retrying with images=image...")
        result = captioner(images=image)
        print("Success (with images kwarg):", result)
    except Exception as e2:
        print("Failed (with images kwarg):", e2)
