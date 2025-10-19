# summarizer/llama_local.py
from __future__ import annotations
from dataclasses import dataclass
import os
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
        if not text.strip():
            return "Нет новых сообщений."
        
        system = SYSTEM_PROMPT.format(n=max_points)
        user = USER_PROMPT.format(body=text, n=max_points)

        try:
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
        except Exception as e:
            return f"Ошибка суммаризации: {str(e)}"
