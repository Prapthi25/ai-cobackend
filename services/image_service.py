import requests, os, io, time
from PIL import Image

# 🔗 Colab endpoint (copy from ngrok output)
COLAB_URL = "https://proindustrial-catrina-patellar.ngrok-free.dev"

# 📁 Where images will be saved
OUTPUT_DIR = "backend/generated_images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def generate_ai_image(prompt: str):
    """Send a prompt to Colab GPU and save the returned image."""
    try:
        print(f"[INFO] Generating image for: {prompt}")

        # Send request to Colab’s /generate endpoint
        response = requests.post(
            f"{COLAB_URL}/generate",
            json={"prompt": prompt},
            timeout=300  # allow up to 5 minutes
        )

        if response.status_code != 200:
            raise Exception(f"Colab API error: {response.text}")

        # Convert binary image data to PNG
        image = Image.open(io.BytesIO(response.content))
        filename = f"{prompt[:40].replace(' ', '_')}_{int(time.time())}.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        image.save(filepath)

        print(f"[SUCCESS] Image saved at: {filepath}")
        return f"/generated_images/{filename}"

    except Exception as e:
        print(f"[ERROR] Image generation failed: {str(e)}")
        raise Exception(f"500: {str(e)}")
