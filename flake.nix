{
  description = "Digest Agent - local LLM summarizer with Telegram connector";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-24.05";

  outputs = { self, nixpkgs }:
  let
    system = "x86_64-linux"; # Change if needed
    pkgs = import nixpkgs { inherit system; };

    py = pkgs.python311;
    # Minimal Python with pip - install packages via requirements.txt
    pythonEnv = py.withPackages (ps: with ps; [
      pip
      setuptools
      wheel
    ]);
  in
  {
    devShells.${system}.default = pkgs.mkShell {
      packages = [
        pythonEnv
        pkgs.openblas  # For llama-cpp-python CPU acceleration
        pkgs.cmake     # Required for building llama-cpp-python
        pkgs.git
      ];

      # Convenient environment variables
      shellHook = ''
        echo "🐍 Python: $(python --version)"
        echo "📁 Working directory: $(pwd)"
        
        # Create and activate virtual environment
        if [ ! -d ".venv" ]; then
          echo "🔧 Creating virtual environment..."
          python -m venv .venv
        fi
        
        source .venv/bin/activate
        
        # Install dependencies if not already installed
        if [ ! -f .deps_installed ]; then
          echo "📦 Installing Python dependencies..."
          pip install --upgrade pip
          pip install -r requirements.txt -r requirements-test.txt
          touch .deps_installed
          echo "✅ Dependencies installed"
        fi
        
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

    # Optional: simple runner as flake app
    apps.${system}.run = {
      type = "app";
      program = "${pythonEnv}/bin/python";
      args = [ "main.py" ];
    };
  };
}
