# summarizer/llama_local.py
from __future__ import annotations
from dataclasses import dataclass
import os
import time
from llama_cpp import Llama

SYSTEM_PROMPT = (
    "You are a concise Russian news summarizer. "
    "Return a bullet list (•) with at most {n} short points. "
    "Preserve names and explicit links if present. "
    "Ignore memes/stickers/low-signal forwards."
)

USER_PROMPT = """Текст сообщений (может быть из разных чатов):
---
{body}
---
Сформируй краткую выжимку (макс {n} пунктов). Русский язык.
"""

@dataclass
class LocalSummarizer:
    model_path: str
    n_ctx: int = 4096
    chunk_size: int = 8000  # Characters per chunk for large texts

    def __post_init__(self):
        # Auto-download model if not found
        if not os.path.exists(self.model_path):
            self._download_model()
        self.llm = Llama(model_path=self.model_path, n_ctx=self.n_ctx)

    def _download_model(self):
        """Download the default Qwen2.5-3B-Instruct model if not found"""
        repo_id = "Qwen/Qwen2.5-3B-Instruct-GGUF"
        filename = "qwen2.5-3b-instruct-q4_k_m.gguf"
        print(f"🔽 Model not found locally, downloading {repo_id}/{filename}...")
        
        # Create models directory if it doesn't exist
        os.makedirs("models", exist_ok=True)
        
        # Download using llama-cpp-python's built-in downloader
        self.llm = Llama.from_pretrained(
            repo_id=repo_id,
            filename=filename,
            local_dir="models"
        )
        self.model_path = f"models/{filename}"

    def summarize(self, text: str, max_points: int = 5) -> str:
        """Main summarization method with automatic context handling."""
        if not text.strip():
            return "Нет новых сообщений."
        
        print(f"📊 Processing {len(text)} characters...")
        start_time = time.time()
        
        try:
            result = self._summarize_safe(text, max_points)
            elapsed = time.time() - start_time
            print(f"✅ Summarization completed in {elapsed:.1f}s")
            return result
        except Exception as e:
            error_msg = str(e).lower()
            if any(phrase in error_msg for phrase in [
                "exceed context window", 
                "requested tokens", 
                "context length",
                "too many tokens"
            ]):
                print("⚠️ Text too large for context window, splitting into chunks...")
                return self.summarize_large_text(text, max_points)
            else:
                return f"Ошибка суммаризации: {str(e)}"

    def _summarize_safe(self, text: str, max_points: int) -> str:
        """Safe summarization without context overflow handling."""
        system = SYSTEM_PROMPT.format(n=max_points)
        user = USER_PROMPT.format(body=text, n=max_points)

        out = self.llm.create_chat_completion(
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.3,
            top_p=0.9,
            max_tokens=256,
        )
        return out["choices"][0]["message"]["content"].strip()

    def summarize_large_text(self, text: str, max_points: int = 5) -> str:
        """
        Split large text into chunks, summarize each chunk, then create final summary.
        """
        chunks = self._split_text(text, self.chunk_size)
        print(f"✂️ Text split into {len(chunks)} chunks")
        
        summaries = []
        for i, chunk in enumerate(chunks, start=1):
            chunk_len = len(chunk)
            print(f"🧩 Processing chunk {i}/{len(chunks)} ({chunk_len} chars)")
            
            chunk_start = time.time()
            partial_summary = self._summarize_safe(chunk, max_points=max_points)
            chunk_time = time.time() - chunk_start
            
            print(f"   ✅ Chunk {i} completed in {chunk_time:.1f}s")
            summaries.append(f"=== Часть {i} ===\n{partial_summary}")

        # Combine all chunk summaries
        combined = "\n\n".join(summaries)
        print(f"🌀 Creating final digest from {len(summaries)} chunk summaries...")
        
        final_start = time.time()
        final_summary = self._summarize_safe(combined, max_points=max_points)
        final_time = time.time() - final_start
        
        print(f"✅ Final digest completed in {final_time:.1f}s")
        return final_summary

    def _split_text(self, text: str, chunk_size: int) -> list[str]:
        """Split text into chunks without breaking words."""
        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0
        
        for word in words:
            word_length = len(word) + 1  # +1 for space
            
            # If adding this word would exceed chunk size, start new chunk
            if current_length + word_length > chunk_size and current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = [word]
                current_length = word_length
            else:
                current_chunk.append(word)
                current_length += word_length
        
        # Add the last chunk if it has content
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks
