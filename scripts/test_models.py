#!/usr/bin/env python3
"""
Model benchmarking script for digest agent
Tests various GGUF models for performance and quality
"""
import os
import time
import csv
from pathlib import Path
from typing import List, Tuple, Dict
from llama_cpp import Llama

# Model configurations to test
MODELS = [
    ("Qwen/Qwen2.5-3B-Instruct-GGUF", "qwen2.5-3b-instruct-q4_k_m.gguf"),
    ("TheBloke/Mistral-7B-Instruct-v0.2-GGUF", "mistral-7b-instruct-v0.2.Q4_K_M.gguf"),
    ("microsoft/Phi-3-mini-4k-instruct-gguf", "Phi-3-mini-4k-instruct-q4_k_m.gguf"),
]

SAMPLE_TEXT = """[Новости Tech]:
- Вышел релиз Python 3.13 с улучшенным GIL и новыми возможностями.
- Telegram готовит публичное API для интеграции ботов с LLM-моделями.
- В Казахстане открыт новый дата-центр Google Cloud для региона.
- OpenAI анонсировала обновления в GPT-4 с улучшенной поддержкой кода.
- Появились новые возможности в GitHub Copilot для разработчиков.

[Экономика]:
- Курс биткоина достиг нового максимума за этот год.
- Центробанк планирует изменения в регулировании криптовалют.
- Новые стартапы получили рекордные инветиции в сфере AI.
"""

def benchmark_model(repo_id: str, filename: str) -> Dict:
    """Benchmark a single model and return results"""
    print(f"\n{'='*60}")
    print(f"Testing {repo_id}/{filename}")
    print('='*60)
    
    results = {
        'model': repo_id,
        'filename': filename,
        'size': 'unknown',
        'quantization': filename.split('.')[-2] if '.' in filename else 'unknown',
        'load_time': 0,
        'inference_time': 0,
        'tokens_per_second': 0,
        'output_sample': '',
        'error': None
    }
    
    try:
        # Model loading benchmark
        print("📥 Loading model...")
        t0 = time.perf_counter()
        
        # Ensure models directory exists
        os.makedirs("models", exist_ok=True)
        
        # Try to load from local first, then download if needed
        local_path = f"models/{filename}"
        if os.path.exists(local_path):
            print(f"🔍 Found local model: {local_path}")
            llm = Llama(model_path=local_path, n_ctx=2048, verbose=False)
        else:
            print(f"🔽 Downloading {repo_id}/{filename}...")
            llm = Llama.from_pretrained(
                repo_id=repo_id, 
                filename=filename,
                local_dir="models",
                n_ctx=2048,
                verbose=False
            )
        
        load_time = time.perf_counter() - t0
        results['load_time'] = load_time
        print(f"✅ Model loaded in {load_time:.2f}s")
        
        # Get model size if possible
        if os.path.exists(local_path):
            size_mb = os.path.getsize(local_path) / (1024 * 1024)
            results['size'] = f"{size_mb:.1f}MB"
        
        # Inference benchmark
        print("🧠 Running inference benchmark...")
        prompt = f"Сделай краткий дайджест в 3-5 пунктов:\n\n{SAMPLE_TEXT}"
        
        t0 = time.perf_counter()
        response = llm.create_chat_completion(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=256,
            temperature=0.3,
            top_p=0.9,
            stop=None
        )
        inference_time = time.perf_counter() - t0
        
        # Extract response text
        response_text = response["choices"][0]["message"]["content"].strip()
        
        # Calculate tokens per second (rough estimate)
        output_tokens = len(response_text.split())  # Rough token count
        tokens_per_second = output_tokens / inference_time if inference_time > 0 else 0
        
        results.update({
            'inference_time': inference_time,
            'tokens_per_second': tokens_per_second,
            'output_sample': response_text[:200] + '...' if len(response_text) > 200 else response_text
        })
        
        print(f"⚡ Inference completed in {inference_time:.2f}s")
        print(f"📊 Estimated speed: {tokens_per_second:.1f} tokens/sec")
        print(f"📝 Output preview:\n{response_text[:150]}...")
        
    except Exception as e:
        error_msg = str(e)
        results['error'] = error_msg
        print(f"❌ Error: {error_msg}")
    
    return results

def save_results_csv(results: List[Dict], output_path: str = "benchmarks/results.csv"):
    """Save benchmark results to CSV file"""
    os.makedirs("benchmarks", exist_ok=True)
    
    fieldnames = [
        'model', 'filename', 'size', 'quantization', 
        'load_time', 'inference_time', 'tokens_per_second', 
        'output_sample', 'error'
    ]
    
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)
    
    print(f"\n📊 Results saved to: {output_path}")

def print_summary(results: List[Dict]):
    """Print a summary comparison of results"""
    print(f"\n{'='*80}")
    print("BENCHMARK SUMMARY")
    print('='*80)
    
    print(f"{'Model':<35} {'Load Time':<12} {'Inference':<12} {'Speed':<15} {'Status'}")
    print('-'*80)
    
    for result in results:
        model_name = result['model'].split('/')[-1][:30]
        load_time = f"{result['load_time']:.2f}s" if result['load_time'] else "N/A"
        inference_time = f"{result['inference_time']:.2f}s" if result['inference_time'] else "N/A"
        speed = f"{result['tokens_per_second']:.1f} tok/s" if result['tokens_per_second'] else "N/A"
        status = "✅ OK" if not result['error'] else "❌ Error"
        
        print(f"{model_name:<35} {load_time:<12} {inference_time:<12} {speed:<15} {status}")
    
    # Find best performing model
    successful_results = [r for r in results if not r['error'] and r['tokens_per_second']]
    if successful_results:
        best_model = max(successful_results, key=lambda x: x['tokens_per_second'])
        print(f"\n🏆 Best performing model: {best_model['model']}")
        print(f"   Speed: {best_model['tokens_per_second']:.1f} tokens/sec")
        print(f"   Load time: {best_model['load_time']:.2f}s")

def main():
    """Main benchmarking function"""
    print("🚀 Starting model benchmarking for digest agent")
    print(f"📁 Models will be stored in: {os.path.abspath('models')}")
    print(f"📊 Results will be saved to: {os.path.abspath('benchmarks/results.csv')}")
    
    results = []
    
    for repo_id, filename in MODELS:
        try:
            result = benchmark_model(repo_id, filename)
            results.append(result)
        except KeyboardInterrupt:
            print("\n🛑 Benchmarking interrupted by user")
            break
        except Exception as e:
            print(f"❌ Unexpected error with {repo_id}: {e}")
            results.append({
                'model': repo_id,
                'filename': filename,
                'error': str(e),
                'load_time': 0,
                'inference_time': 0,
                'tokens_per_second': 0,
                'output_sample': '',
                'size': 'unknown',
                'quantization': 'unknown'
            })
    
    if results:
        save_results_csv(results)
        print_summary(results)
        
        print(f"\n💡 Recommendation:")
        print("   For production use, choose the model with the best balance")
        print("   of speed and quality based on your hardware constraints.")
        print("   Qwen2.5-3B-Instruct is generally recommended for Russian text.")
    
    print("\n🎉 Benchmarking complete!")

if __name__ == "__main__":
    main()
