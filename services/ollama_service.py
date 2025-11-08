import os
import httpx
import asyncio
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "../.env"))

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = os.getenv("LLM_MODEL", "tinyllama")

client = httpx.AsyncClient(timeout=httpx.Timeout(25.0))

def detect_tone_from_prompt(prompt: str) -> str:
    """
    Automatically detect the intended tone from the user's prompt.
    Returns: professional, creative, emotional, or humorous
    """
    prompt_lower = prompt.lower()
    
    # Keywords for different tones
    creative_keywords = ['creative', 'imaginative', 'artistic', 'innovative', 'story', 'poem', 'fiction', 'fantasy', 'design', 'invent']
    emotional_keywords = ['emotional', 'heartfelt', 'touching', 'moving', 'inspire', 'motivate', 'feelings', 'personal', 'love', 'passion']
    humorous_keywords = ['funny', 'humorous', 'joke', 'comedy', 'amusing', 'witty', 'sarcastic', 'entertaining', 'laugh', 'hilarious']
    professional_keywords = ['professional', 'business', 'formal', 'report', 'analysis', 'corporate', 'technical', 'document', 'proposal']
    
    # Count keyword matches
    scores = {
        'creative': sum(1 for kw in creative_keywords if kw in prompt_lower),
        'emotional': sum(1 for kw in emotional_keywords if kw in prompt_lower),
        'humorous': sum(1 for kw in humorous_keywords if kw in prompt_lower),
        'professional': sum(1 for kw in professional_keywords if kw in prompt_lower)
    }
    
    # Return the tone with highest score, default to professional
    max_tone = max(scores, key=scores.get)
    return max_tone if scores[max_tone] > 0 else 'professional'

def build_prompt_with_tone(user_prompt: str, tone: str) -> str:
    """
    Build an enhanced prompt with tone instructions.
    """
    tone_instructions = {
        'professional': 'Write in a professional, clear, and formal tone. Focus on clarity and precision.',
        'creative': 'Write in a creative, imaginative, and artistic tone. Be expressive and original.',
        'emotional': 'Write in an emotional, heartfelt, and touching tone. Connect with feelings and inspire.',
        'humorous': 'Write in a humorous, witty, and entertaining tone. Make it fun and engaging.'
    }
    
    instruction = tone_instructions.get(tone, tone_instructions['professional'])
    
    return f"{instruction}\n\nUser request: {user_prompt}\n\nResponse:"

async def generate_ai_response(prompt: str, tone: str = None) -> str:
    """
    Fast, optimized async call to Ollama model with automatic tone detection.
    
    Args:
        prompt: The user's input prompt
        tone: Optional tone override. If not provided, will be auto-detected.
    
    Returns:
        The AI-generated response
    """
    try:
        # Auto-detect tone if not provided
        if tone is None:
            tone = detect_tone_from_prompt(prompt)
        
        # Build enhanced prompt with tone
        enhanced_prompt = build_prompt_with_tone(prompt, tone)
        
        payload = {
            "model": MODEL, 
            "prompt": enhanced_prompt[:1500], 
            "stream": False
        }
        
        resp = await client.post(OLLAMA_URL, json=payload)
        
        if resp.status_code != 200:
            return f"Error: Ollama {resp.status_code} - {resp.text[:80]}"
        
        data = resp.json()
        return data.get("response", "").strip() or "No output."
        
    except asyncio.TimeoutError:
        return "Error: Ollama request timed out after 25s."
    except Exception as e:
        return f"Ollama call failed: {e}"
