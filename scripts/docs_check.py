from pathlib import Path

root = Path(__file__).resolve().parents[1]
required = [
    "README.md", "Makefile", "docker-compose.yml", ".gitignore", "LICENSE",
    "portal/app.py", "services/catalog-service/app/main.py",
    "services/order-service/app/main.py",
    ".github/workflows/ci.yml",
]
missing = [path for path in required if not (root / path).exists()]
if missing:
    raise SystemExit("Missing required files: " + ", ".join(missing))
print("Documentation consistency check: required files exist")
