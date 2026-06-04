// API Configuration
const API_URL = 'http://localhost:5000/api';

// Global variables
let currentImage = null;

// Navigation
function navigateToApp() {
    window.location.href = 'app.html';
}

function navigateToHome() {
    window.location.href = 'index.html';
}

// Three.js 3D Background
function initThreeBackground() {
    const container = document.getElementById('three-container');
    if (!container) return;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });

    renderer.setSize(window.innerWidth, window.innerHeight);
    container.appendChild(renderer.domElement);

    // Create particles
    const particlesGeometry = new THREE.BufferGeometry();
    const particlesCount = 5000;
    const posArray = new Float32Array(particlesCount * 3);

    for (let i = 0; i < particlesCount * 3; i++) {
        posArray[i] = (Math.random() - 0.5) * 100;
    }

    particlesGeometry.setAttribute('position', new THREE.BufferAttribute(posArray, 3));

    const particlesMaterial = new THREE.PointsMaterial({
        size: 0.15,
        color: 0x00dbde,
        transparent: true,
        opacity: 0.8,
        blending: THREE.AdditiveBlending
    });

    const particlesMesh = new THREE.Points(particlesGeometry, particlesMaterial);
    scene.add(particlesMesh);

    // Add rotating torus
    const geometry = new THREE.TorusGeometry(10, 3, 16, 100);
    const material = new THREE.MeshBasicMaterial({
        color: 0xfc00ff,
        wireframe: true,
        transparent: true,
        opacity: 0.3
    });
    const torus = new THREE.Mesh(geometry, material);
    scene.add(torus);

    camera.position.z = 30;

    // Animation loop
    function animate() {
        requestAnimationFrame(animate);

        particlesMesh.rotation.y += 0.001;
        particlesMesh.rotation.x += 0.0005;

        torus.rotation.x += 0.01;
        torus.rotation.y += 0.005;

        renderer.render(scene, camera);
    }

    animate();

    // Handle window resize
    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });
}

// Input Method Toggle
function toggleInputMethod() {
    const method = document.querySelector('input[name="inputMethod"]:checked').value;
    const uploadSection = document.getElementById('uploadSection');
    const urlSection = document.getElementById('urlSection');

    if (method === 'upload') {
        uploadSection.style.display = 'block';
        urlSection.style.display = 'none';
    } else {
        uploadSection.style.display = 'none';
        urlSection.style.display = 'block';
    }

    // Reset preview
    hidePreview();
}

// File Selection
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file && file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = function (e) {
            currentImage = file;
            showPreview(e.target.result);
        };
        reader.readAsDataURL(file);
    }
}

// Drag and Drop
const dropZone = document.getElementById('dropZone');
if (dropZone) {
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = '#fc00ff';
        dropZone.style.background = 'rgba(252, 0, 255, 0.1)';
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.style.borderColor = 'rgba(0, 219, 222, 0.6)';
        dropZone.style.background = 'rgba(255, 255, 255, 0.05)';
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = 'rgba(0, 219, 222, 0.6)';
        dropZone.style.background = 'rgba(255, 255, 255, 0.05)';

        const file = e.dataTransfer.files[0];
        if (file && file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = function (event) {
                currentImage = file;
                showPreview(event.target.result);
            };
            reader.readAsDataURL(file);
        }
    });
}

// Load Image from URL
async function loadImageFromUrl() {
    const urlInput = document.getElementById('imageUrl');
    const url = urlInput.value.trim();

    if (!url) {
        showError('Please enter an image URL');
        return;
    }

    showLoading();
    hideError();

    try {
        // Fetch image through backend proxy to avoid CORS/ORB issues
        const response = await fetch(`${API_URL}/proxy-image`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();

        if (data.success) {
            currentImage = data.dataUrl; // Send the proxy-fetched base64 image directly to avoid external blocks
            showPreview(data.dataUrl); // Use base64 data URL for preview
        } else {
            showError(data.error || 'Failed to load image from URL');
        }
    } catch (error) {
        showError('Failed to load image. Make sure the backend is running and the URL is valid.');
    } finally {
        hideLoading();
    }
}

// Show Image Preview
function showPreview(imageSrc) {
    const previewSection = document.getElementById('previewSection');
    const previewImage = document.getElementById('previewImage');

    previewImage.src = imageSrc;
    previewSection.style.display = 'block';

    hideError();
    hideCaption();
}

// Hide Preview
function hidePreview() {
    const previewSection = document.getElementById('previewSection');
    if (previewSection) {
        previewSection.style.display = 'none';
    }
    currentImage = null;
    hideCaption();
    hideError();
}

// Generate Caption
async function generateCaption() {
    if (!currentImage) {
        showError('Please select an image first');
        return;
    }

    showLoading();
    hideError();
    hideCaption();

    try {
        let response;

        if (currentImage instanceof File) {
            // It's a File object - send as FormData
            const formData = new FormData();
            formData.append('image', currentImage);

            response = await fetch(`${API_URL}/caption`, {
                method: 'POST',
                body: formData
            });
        } else if (typeof currentImage === 'string') {
            // It's a string - could be a regular URL or a data URL
            response = await fetch(`${API_URL}/caption`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ imageUrl: currentImage })
            });
        } else {
            showError('Invalid image type');
            hideLoading();
            return;
        }

        const data = await response.json();

        if (data.success) {
            showCaption(data.caption);
        } else {
            showError(data.error || 'Failed to generate caption');
        }
    } catch (error) {
        showError('Failed to connect to the server. Make sure the backend is running.');
    } finally {
        hideLoading();
    }
}

// UI Helper Functions
function showLoading() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) spinner.style.display = 'block';
}

function hideLoading() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) spinner.style.display = 'none';
}

function showCaption(caption) {
    const captionResult = document.getElementById('captionResult');
    const captionText = document.getElementById('captionText');

    if (captionResult && captionText) {
        captionText.textContent = caption;
        captionResult.style.display = 'block';
    }
}

function hideCaption() {
    const captionResult = document.getElementById('captionResult');
    if (captionResult) {
        captionResult.style.display = 'none';
    }
}

function showError(message) {
    const errorMessage = document.getElementById('errorMessage');
    const errorText = document.getElementById('errorText');

    if (errorMessage && errorText) {
        errorText.textContent = message;
        errorMessage.style.display = 'block';
    }
}

function hideError() {
    const errorMessage = document.getElementById('errorMessage');
    if (errorMessage) {
        errorMessage.style.display = 'none';
    }
}

// Initialize Three.js background on page load
document.addEventListener('DOMContentLoaded', () => {
    initThreeBackground();
});
