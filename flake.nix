{
  description = "Digest Agent - local LLM summarizer with Telegram connector";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
  let
    system = "x86_64-linux"; # Change if needed
    pkgs = import nixpkgs { inherit system; };

    py = pkgs.python312;
    python-env = py.withPackages (ps: with ps; [
      # Core dependencies
      telethon
      pyyaml
      jinja2
      
      # Testing dependencies  
      pytest
      pytest-cov
      pytest-asyncio
      hypothesis
      freezegun
      
      # Development tools
      pip
      setuptools
      wheel

      # LLM dependencies
      llama-cpp-python
      huggingface-hub
    ]);
  in
  {
    devShells.${system}.default = pkgs.mkShell {
      packages = [
        python-env
        pkgs.openblas  # For llama-cpp-python CPU acceleration
        pkgs.cmake     # Required for building llama-cpp-python
        pkgs.pkg-config  # Required for building llama-cpp-python
        pkgs.git
        pkgs.ruff      # Linting tool
        pkgs.mypy      # Type checking
      ];

      # Environment setup
      shellHook = ''
        echo "🐍 Python: $(python --version)"
        echo "📁 Working directory: $(pwd)"
        
        # Set PYTHONPATH so tests can find our modules
        export PYTHONPATH=".:$PYTHONPATH"
        
        echo "✅ Dev shell ready. Available commands:"
        echo "   python main.py                    - Run the digest agent"
        echo "   TEST_FAKE=1 python main.py        - Run with fake data (for testing)"
        echo "   pytest                            - Run tests"
        echo "   ruff check .                      - Lint code" 
        echo "   mypy .                            - Type check"
        echo "   python scripts/test_models.py     - Benchmark models"
        echo "   python scripts/download_model.py  - Download default model"
        echo ""
        echo "💡 First run? Edit config.yaml with your Telegram API credentials"
        echo "   Get them from: https://my.telegram.org"
      '';
    };
  };
}
