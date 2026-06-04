from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration
import requests
from io import BytesIO
import base64
import os

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'frontend')

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)


@app.route('/')
def serve_index():
    """Serve the frontend index.html."""
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.route('/<path:filename>')
def serve_frontend(filename):
    """Serve frontend static files (CSS, JS, images, etc.)."""
    filepath = os.path.join(FRONTEND_DIR, filename)
    if os.path.isfile(filepath):
        return send_from_directory(FRONTEND_DIR, filename)
    return jsonify({'error': 'Not found'}), 404


@app.route('/favicon.ico')
def favicon():
    """Return empty favicon to suppress 404 errors."""
    return Response(status=204)

# Global variables for model and processor
processor = None
model = None

def load_model_if_needed():
    global processor, model
    if processor is None or model is None:
        print("Loading BLIP model...")
        processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-large")
        model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-large")
        print("Model loaded successfully!")
    return processor, model

@app.route('/api/caption', methods=['POST'])
def generate_caption():
    try:
        proc, mod = load_model_if_needed()
        image = None
        
        # Check if image file was uploaded
        if 'image' in request.files:
            file = request.files['image']
            image = Image.open(file.stream).convert('RGB')
        
        # Check if JSON body was provided
        elif request.is_json:
            json_data = request.json
            
            # Check imageUrl field
            if 'imageUrl' in json_data:
                url = json_data['imageUrl']
                
                # Handle base64 data URLs (data:image/jpeg;base64,...)
                if url.startswith('data:'):
                    base64_str = url.split(',', 1)[1]
                    image_data = base64.b64decode(base64_str)
                    image = Image.open(BytesIO(image_data)).convert('RGB')
                else:
                    # Regular HTTP URL
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                    }
                    response = requests.get(url, headers=headers, timeout=15)
                    response.raise_for_status()
                    image = Image.open(BytesIO(response.content)).convert('RGB')
            
            # Check imageBase64 field
            elif 'imageBase64' in json_data:
                base64_str = json_data['imageBase64'].split(',', 1)[1]
                image_data = base64.b64decode(base64_str)
                image = Image.open(BytesIO(image_data)).convert('RGB')
        
        else:
            return jsonify({'error': 'No image provided or invalid format'}), 400
        
        # Generate caption
        print("Generating caption...")
        inputs = proc(image, return_tensors="pt")
        out = mod.generate(**inputs)
        caption = proc.decode(out[0], skip_special_tokens=True)
        print(f"Generated: {caption}")
        
        return jsonify({
            'success': True,
            'caption': caption
        })
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/proxy-image', methods=['POST'])
def proxy_image():
    """Fetch an image from a URL and return it as a base64 data URL to avoid CORS issues."""
    try:
        data = request.json
        url = data.get('url', '')
        if not url:
            return jsonify({'error': 'No URL provided'}), 400

        response = requests.get(url, timeout=15, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        response.raise_for_status()

        content_type = response.headers.get('Content-Type', 'image/jpeg')
        b64 = base64.b64encode(response.content).decode('utf-8')
        data_url = f"data:{content_type};base64,{b64}"

        return jsonify({'success': True, 'dataUrl': data_url})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy', 
        'model_loaded': processor is not None,
        'model_type': 'BLIP Large'
    })

if __name__ == '__main__':
    # Initialize model before starting server
    load_model_if_needed()
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
