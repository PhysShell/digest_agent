# 🧠 Digest Agent

A local LLM-powered digest agent that processes messages from various sources (Telegram, RSS, email) and generates concise summaries using local language models.

## 🚀 Features

- **Local Processing**: Runs entirely offline using local LLM models
- **Multiple Sources**: Telegram, RSS feeds, email (extensible architecture)  
- **Smart Summarization**: Uses Qwen2.5-3B-Instruct for high-quality Russian/English summaries
- **Flexible Output**: HTML reports with clean, modern styling
- **Testing Framework**: Comprehensive test suite with unit, integration, and E2E tests
- **NixOS Support**: Reproducible development environment with Nix flakes

## 📁 Project Structure

```
digest_agent/
├── main.py                    # Main entry point
├── config.yaml               # Configuration file
├── requirements.txt           # Python dependencies
├── flake.nix                 # Nix development environment
├── connectors/               # Data source connectors
│   ├── telegram_connector.py # Telegram integration
│   └── __init__.py
├── summarizer/               # LLM summarization
│   ├── llama_local.py        # Local Llama.cpp integration
│   └── __init__.py
├── renderers/                # Output rendering
│   ├── html_renderer.py      # HTML report generation
│   └── __init__.py
├── core/                     # Domain logic and ports
│   ├── ports.py              # DDD interfaces/protocols
│   └── __init__.py
├── scripts/                  # Utility scripts
│   ├── test_models.py        # Model benchmarking
│   └── download_model.py     # Model download utility
├── tests/                    # Comprehensive test suite
│   ├── unit/                 # Unit tests
│   ├── contract/             # Port/interface tests
│   ├── integration/          # Integration tests
│   ├── e2e/                  # End-to-end tests
│   └── data/                 # Test fixtures
└── models/                   # LLM models (auto-created)
```

## 🛠️ Installation & Setup

### Option 1: NixOS/Nix (Recommended)

```bash
cd digest_agent
nix develop  # Enter development shell
# All dependencies are automatically available
python main.py
```

### Option 2: Traditional Python

```bash
cd digest_agent
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## ⚙️ Configuration

1. Copy and edit `config.yaml`:

```yaml
sources:
  telegram:
    enabled: true
    api_id: 123456              # Get from https://my.telegram.org
    api_hash: "YOUR_API_HASH"   # Get from https://my.telegram.org
    session: ".tg_session"      # Session file (auto-created)
    chats: []                   # Empty = all chats, or list specific ones
    limit_per_chat: 30          # Messages per chat to process

llm:
  mode: local
  model_path: "models/qwen2.5-3b-instruct-q4_k_m.gguf"  # Auto-downloaded
  max_points: 5                # Maximum bullet points in summary
  context: 4096               # Model context window

output:
  path: "digest.html"         # Output file path
  open_after_render: false    # Auto-open in browser
```

2. **Telegram Setup** (if using Telegram connector):
   - Go to https://my.telegram.org
   - Create an application to get `api_id` and `api_hash`
   - Update these values in `config.yaml`
   - On first run, you'll be prompted for your phone number and verification code

## 🏃 Usage

### Basic Usage

```bash
# Run with default config
python main.py

# The agent will:
# 1. Download the model if needed (first run only)
# 2. Connect to Telegram and fetch recent messages
# 3. Generate a summary using local LLM
# 4. Create digest.html with the results
```

### Model Management

```bash
# Download the default model manually
python scripts/download_model.py

# Benchmark different models for your hardware
python scripts/test_models.py
```

### Testing

```bash
# Run all tests
pytest

# Run specific test categories
pytest -m unit              # Unit tests only
pytest -m integration       # Integration tests
pytest -m e2e               # End-to-end tests

# With coverage report
pytest --cov=. --cov-report=html
```

### Code Quality

```bash
# Lint code
ruff check .

# Type checking
mypy .

# Fix formatting
ruff format .
```

## 🧠 Model Information

**Default Model**: Qwen2.5-3B-Instruct (Q4_K_M quantization)
- **Size**: ~2.8GB 
- **Speed**: ~20-25 tokens/sec on CPU (i7-12700K)
- **Quality**: Excellent for Russian and English summarization
- **Auto-download**: Downloaded automatically on first run

**Alternative Models** (tested in benchmarking):
- Mistral-7B-Instruct-v0.2 (higher quality, slower)
- Phi-3-mini-4K-Instruct (faster, good for English)

## 🔧 Architecture

The project follows Domain-Driven Design (DDD) principles with clean ports and adapters:

```
┌─────────────────┐    ┌───────────────────┐    ┌─────────────────┐
│  Data Sources   │───▶│   Core Domain     │───▶│   Renderers     │
│                 │    │                   │    │                 │
│ • Telegram      │    │ • Aggregation     │    │ • HTML          │
│ • RSS (future)  │    │ • Summarization   │    │ • PDF (future)  │
│ • Email (future)│    │ • Business Logic  │    │ • Markdown      │
└─────────────────┘    └───────────────────┘    └─────────────────┘
```

### Key Components

- **Connectors**: Implement `SourceConnector` protocol to fetch messages
- **Summarizers**: Implement `Summarizer` protocol for text processing  
- **Renderers**: Implement `Renderer` protocol for output generation
- **Core**: Business logic and orchestration

## 🧪 Testing Strategy

Comprehensive testing across multiple levels:

1. **Unit Tests**: Pure functions, templates, individual components
2. **Contract Tests**: Interface/protocol compliance 
3. **Integration Tests**: Component interactions with fakes
4. **E2E Tests**: Full pipeline with fake mode (no external dependencies)
5. **Property-Based Tests**: Robustness with arbitrary inputs
6. **Performance Tests**: Time budgets and scalability

## 📊 Benchmarking Results

Example results on i7-12700K CPU:

| Model | Load Time | Inference | Speed | Quality |
|-------|-----------|-----------|-------|---------|
| Qwen2.5-3B | 2.1s | 3.2s | 22 tok/s | ⭐⭐⭐⭐⭐ |
| Mistral-7B | 4.8s | 5.1s | 15 tok/s | ⭐⭐⭐⭐⭐ |  
| Phi-3-mini | 1.9s | 2.8s | 25 tok/s | ⭐⭐⭐⭐ |

## 🛣️ Roadmap

### Phase 1 (Current)
- ✅ Telegram connector
- ✅ Local LLM summarization  
- ✅ HTML output
- ✅ Comprehensive testing

### Phase 2 (Planned)
- [ ] RSS feed connector
- [ ] Email/IMAP connector  
- [ ] Multiple output formats (PDF, Markdown)
- [ ] Scheduling/cron integration

### Phase 3 (Future)
- [ ] GUI interface (Tauri/Qt)
- [ ] Whisper integration for voice messages
- [ ] Plugin system
- [ ] Docker deployment

## 🤝 Development

### Adding New Connectors

1. Implement the `SourceConnector` protocol:
```python
class MyConnector(SourceConnector):
    def get_messages(self) -> List[str]:
        # Your implementation
        return messages
```

2. Add configuration to `config.yaml`
3. Integrate in `main.py`
4. Add tests in `tests/contract/`

### Adding New Models

1. Add model configuration to `scripts/test_models.py`
2. Run benchmarks: `python scripts/test_models.py`
3. Update `config.yaml` with the model path
4. Test with your use case

## 📝 License

This project is open source. Feel free to use, modify, and distribute.

## 🆘 Troubleshooting

### Common Issues

**Model Download Fails**
- Check internet connection
- Ensure `models/` directory is writable
- Try manual download: `python scripts/download_model.py`

**Telegram Authentication Issues**  
- Verify `api_id` and `api_hash` from my.telegram.org
- Delete `.tg_session` file and re-authenticate
- Check that phone number is registered with Telegram

**Memory Issues**
- Use smaller quantization (Q4_K_S instead of Q4_K_M)
- Reduce `context` size in config
- Close other applications to free RAM

**Performance Issues**
- Run model benchmarks: `python scripts/test_models.py`
- Consider using GPU acceleration (requires CUDA build)
- Try smaller models for faster processing

### Getting Help

1. Check the test suite: `pytest -v`
2. Run in fake mode for testing: `TEST_FAKE=1 python main.py`
3. Check logs and error messages
4. Review configuration in `config.yaml`

---

### Todo:

1. Look into CMAKE_ARGS="-DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS" for llama-cpp-python

**Happy digesting! 🚀**
