# 🔧 Direnv Configuration Setup

This project uses **direnv** with **Nix flakes** for secure environment management.

## 🚀 Quick Setup

1. **Install direnv** (if not already installed):
   ```bash
   # NixOS
   nix-env -iA nixpkgs.direnv
   
   # Add to your shell (.bashrc, .zshrc, etc.)
   eval "$(direnv hook bash)"  # or zsh, fish
   ```

2. **Copy environment template**:
   ```bash
   cp .env.template .env
   ```

3. **Edit `.env` with your credentials**:
   ```bash
   # Get API credentials from https://my.telegram.org
   TG_API_ID=123456
   TG_API_HASH=your_api_hash_here
   ```

4. **Allow direnv** (first time only):
   ```bash
   direnv allow
   ```

5. **Test it works**:
   ```bash
   # Environment is automatically loaded when you cd into the directory
   TEST_FAKE=1 python main.py
   ```

## 🔐 How It Works

### Environment Variable Overlay
- **YAML file** (`config.yaml`) contains defaults and non-sensitive settings
- **Environment variables** (from `.env`) override YAML values
- **Secrets stay out of version control** (`.env` is in `.gitignore`)

### Precedence Order
1. **Environment variables** (highest priority)
2. **YAML config file** (fallback)
3. **Code defaults** (lowest priority)

### Key Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `TG_API_ID` | Telegram API ID | `123456` |  
| `TG_API_HASH` | Telegram API Hash | `abc123...` |
| `TG_SESSION` | Session file path | `.tg_session` |
| `LLM_MODEL_PATH` | Custom model path | `models/custom.gguf` |
| `OMP_NUM_THREADS` | CPU threads | `8` (auto-set) |
| `TEST_FAKE` | Use fake connectors | `1` |

## 🧪 Development Workflow

```bash
# Enter directory - environment loads automatically
cd digest_agent

# Check environment is loaded
echo $TG_API_ID

# Run with fake data (no credentials needed)
TEST_FAKE=1 python main.py

# Run with real credentials (from .env)
python main.py

# Run tests
pytest

# Performance is automatically tuned
echo $OMP_NUM_THREADS  # Shows CPU count
```

## 🔒 Security Features

- ✅ **Secrets masked in logs**: API hash shows as `****`
- ✅ **Fail fast**: Missing credentials cause immediate error
- ✅ **No secrets in git**: `.env` is ignored
- ✅ **Template provided**: `.env.template` shows required format

## 🚫 Troubleshooting

**Environment not loading?**
```bash
direnv allow  # Re-allow the .envrc
```

**Missing credentials error?**
```bash
# Check .env file exists and has values
cat .env
```

**Performance tuning:**
```bash
# Threads are auto-set, but you can override
export OMP_NUM_THREADS=4
```

**Reset everything:**
```bash
# Clean reload
direnv reload
```
