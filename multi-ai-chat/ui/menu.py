"""Simple text-menu helpers."""


BANNER = r"""
  ╔══════════════════════════════════════════╗
  ║         Multi-AI Group Chat              ║
  ║   Collaborative AI discussion platform   ║
  ╚══════════════════════════════════════════╝
"""


def print_banner():
    print(BANNER)


def main_menu() -> str:
    """Display the main menu and return the user's choice."""
    print("  Main Menu")
    print("  ─────────")
    print("  1. Configure models")
    print("  2. Start chat session")
    print("  3. Quick start (load all models → start chat)")
    print("  0. Quit")
    return input("  Choice: ").strip()
