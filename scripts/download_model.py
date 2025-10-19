#!/usr/bin/env python3
"""
Simple script to download the default Qwen2.5-3B-Instruct model
"""
import os
from pathlib import Path
from llama_cpp import Llama

def download_default_model():
    """Download the default Qwen2.5-3B-Instruct model"""
    repo_id = "Qwen/Qwen2.5-3B-Instruct-GGUF"
    filename = "qwen2.5-3b-instruct-q4_k_m.gguf"
    
    print(f"🔽 Downloading default model: {repo_id}/{filename}")
    print("📁 This will be saved to the ./models directory")
    
    # Ensure models directory exists
    os.makedirs("models", exist_ok=True)
    
    # Check if already exists
    local_path = Path(f"models/{filename}")
    if local_path.exists():
        size_mb = local_path.stat().st_size / (1024 * 1024)
        print(f"✅ Model already exists: {local_path} ({size_mb:.1f}MB)")
        return str(local_path)
    
    try:
        # Download the model
        llm = Llama.from_pretrained(
            repo_id=repo_id,
            filename=filename,
            local_dir="models",
            verbose=True
        )
        
        print(f"✅ Model downloaded successfully to: {local_path}")
        
        # Test basic functionality
        print("🧪 Testing model with a simple prompt...")
        response = llm.create_chat_completion(
            messages=[{"role": "user", "content": "Привет! Как дела?"}],
            max_tokens=50,
            temperature=0.7
        )
        
        test_response = response["choices"][0]["message"]["content"]
        print(f"📝 Test response: {test_response[:100]}...")
        print("🎉 Model is working correctly!")
        
        return str(local_path)
        
    except Exception as e:
        print(f"❌ Error downloading model: {e}")
        return None

if __name__ == "__main__":
    download_default_model()
