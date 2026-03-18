import json
import os
from pathlib import Path

DEFAULT_CONFIG_PATH = Path(__file__).parent.parent / "config.json"

PROVIDER_FIELDS = {
    "anthropic": [
        ("api_key", "Anthropic API key (or set ANTHROPIC_API_KEY env var)", False),
    ],
    "openai": [
        ("api_key", "OpenAI API key (or set OPENAI_API_KEY env var)", False),
        ("base_url", "Base URL (leave blank for default OpenAI)", True),
    ],
    "ollama": [
        ("base_url", "Ollama base URL", True, "http://localhost:11434"),
    ],
}


class ConfigManager:
    def __init__(self, config_path: Path = DEFAULT_CONFIG_PATH):
        self.config_path = config_path
        self.data: dict = {"models": []}
        self._load()

    def _load(self):
        if self.config_path.exists():
            with open(self.config_path) as f:
                self.data = json.load(f)
            if "models" not in self.data:
                self.data["models"] = []

    def save(self):
        with open(self.config_path, "w") as f:
            json.dump(self.data, f, indent=2)
        print(f"  Config saved to {self.config_path}")

    @property
    def models(self) -> list[dict]:
        return self.data.get("models", [])

    def get_model_names(self) -> list[str]:
        return [m["name"] for m in self.models]

    def run_menu(self):
        """Interactive text menu for managing model configurations."""
        while True:
            print("\n=== Configuration ===")
            print("1. View configured models")
            print("2. Add model")
            print("3. Remove model")
            print("4. Reorder models")
            print("5. Save & return")
            print("0. Return without saving")
            choice = input("Choice: ").strip()

            if choice == "1":
                self._view_models()
            elif choice == "2":
                self._add_model()
            elif choice == "3":
                self._remove_model()
            elif choice == "4":
                self._reorder_models()
            elif choice == "5":
                self.save()
                break
            elif choice == "0":
                break
            else:
                print("  Invalid choice.")

    def _view_models(self):
        if not self.models:
            print("  No models configured.")
            return
        print()
        for i, m in enumerate(self.models, 1):
            base_url = f"  base_url={m['base_url']}" if m.get("base_url") else ""
            print(f"  {i}. [{m['name']}]  provider={m['provider']}  model={m['model_id']}{base_url}")

    def _add_model(self):
        print("\n  Providers: anthropic, openai, ollama")
        provider = input("  Provider: ").strip().lower()
        if provider not in PROVIDER_FIELDS:
            print(f"  Unknown provider '{provider}'.")
            return

        name = input("  Friendly name for this model (e.g. 'claude-3-5'): ").strip()
        if not name:
            print("  Name cannot be empty.")
            return
        if name in self.get_model_names():
            print(f"  A model named '{name}' already exists.")
            return

        model_id = input("  Model ID (e.g. claude-3-5-sonnet-20241022): ").strip()
        if not model_id:
            print("  Model ID cannot be empty.")
            return

        entry: dict = {"name": name, "provider": provider, "model_id": model_id}

        for field_info in PROVIDER_FIELDS[provider]:
            field, prompt, optional = field_info[0], field_info[1], field_info[2]
            default = field_info[3] if len(field_info) > 3 else ""
            display = f"  {prompt}" + (f" [{default}]" if default else "") + ": "
            value = input(display).strip()
            if not value and default:
                value = default
            if value or not optional:
                entry[field] = value

        # Resolve api_key from env if blank
        if provider == "anthropic" and not entry.get("api_key"):
            entry["api_key"] = os.environ.get("ANTHROPIC_API_KEY", "")
        if provider == "openai" and not entry.get("api_key"):
            entry["api_key"] = os.environ.get("OPENAI_API_KEY", "")

        self.data["models"].append(entry)
        print(f"  Added model '{name}'.")

    def _remove_model(self):
        if not self.models:
            print("  No models to remove.")
            return
        self._view_models()
        raw = input("  Enter model number to remove (or blank to cancel): ").strip()
        if not raw:
            return
        try:
            idx = int(raw) - 1
            removed = self.data["models"].pop(idx)
            print(f"  Removed '{removed['name']}'.")
        except (ValueError, IndexError):
            print("  Invalid selection.")

    def _reorder_models(self):
        if len(self.models) < 2:
            print("  Need at least 2 models to reorder.")
            return
        self._view_models()
        print("  Enter new order as comma-separated numbers (e.g. 3,1,2):")
        raw = input("  > ").strip()
        try:
            indices = [int(x.strip()) - 1 for x in raw.split(",")]
            if sorted(indices) != list(range(len(self.models))):
                raise ValueError
            self.data["models"] = [self.data["models"][i] for i in indices]
            print("  Reordered.")
        except (ValueError, IndexError):
            print("  Invalid order — no changes made.")
