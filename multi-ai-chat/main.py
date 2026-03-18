#!/usr/bin/env python3
"""
Multi-AI Group Chat
Entry point: text menu → configure models → chat session.
"""

import sys
import os

# Allow imports from the project root
sys.path.insert(0, os.path.dirname(__file__))

from config import ConfigManager
from chat import ChatSession
from ui import print_banner, main_menu


def start_session(config_manager: ConfigManager, load_all: bool = False):
    session = ChatSession(config_manager)

    if load_all:
        session.load_all_configured_models()
    else:
        # Let user choose which models to add
        if not config_manager.models:
            print("\n  No models configured. Go to Configure first.\n")
            return

        print("\n  Select models to add to this session (blank = add all):")
        for i, m in enumerate(config_manager.models, 1):
            print(f"    {i}. {m['name']}  ({m['provider']}/{m['model_id']})")
        raw = input("  Numbers (comma-separated) or blank for all: ").strip()

        if not raw:
            session.load_all_configured_models()
        else:
            try:
                indices = [int(x.strip()) - 1 for x in raw.split(",")]
                for idx in indices:
                    session.add_model(config_manager.models[idx])
                    print(f"  Added: {config_manager.models[idx]['name']}")
            except (ValueError, IndexError):
                print("  Invalid selection — loading all models.")
                session.load_all_configured_models()

    if not session.active_providers:
        print("  No models loaded. Returning to menu.\n")
        return

    # Optionally set an initial topic
    topic = input("\n  Initial topic (blank to skip): ").strip()
    if topic:
        session.topic = topic

    session.run()


def main():
    print_banner()
    config_manager = ConfigManager()

    while True:
        print()
        choice = main_menu()

        if choice == "1":
            config_manager.run_menu()
        elif choice == "2":
            start_session(config_manager, load_all=False)
        elif choice == "3":
            start_session(config_manager, load_all=True)
        elif choice == "0":
            print("\n  Goodbye!\n")
            break
        else:
            print("  Invalid choice.")


if __name__ == "__main__":
    main()
