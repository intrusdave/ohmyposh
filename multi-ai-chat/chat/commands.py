"""
Slash command registry and handlers.

Commands are registered with @registry.register("/name").
Each handler receives the ChatSession and any trailing arguments.
"""

from __future__ import annotations
import json
from datetime import datetime
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from .session import ChatSession


class CommandRegistry:
    def __init__(self):
        self._handlers: dict[str, Callable] = {}
        self._descriptions: dict[str, str] = {}

    def register(self, name: str, description: str = ""):
        def decorator(fn: Callable):
            self._handlers[name.lower()] = fn
            self._descriptions[name.lower()] = description
            return fn
        return decorator

    def dispatch(self, session: "ChatSession", raw: str) -> bool:
        """
        Try to dispatch a slash command. Returns True if handled.
        raw is the full user input string starting with '/'.
        """
        parts = raw.strip().split(None, 1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        handler = self._handlers.get(cmd)
        if handler is None:
            print(f"  Unknown command '{cmd}'. Type /help for a list.")
            return True
        handler(session, args)
        return True

    def is_command(self, text: str) -> bool:
        return text.strip().startswith("/")


registry = CommandRegistry()


@registry.register("/help", "Show this help message")
def cmd_help(session: "ChatSession", args: str):
    print("\n  Available commands:")
    for name, desc in sorted(registry._descriptions.items()):
        print(f"    {name:<12}  {desc}")
    print()


@registry.register("/topic", "Set the discussion topic: /topic <text>")
def cmd_topic(session: "ChatSession", args: str):
    if not args.strip():
        current = session.topic or "(none)"
        print(f"  Current topic: {current}")
        return
    session.topic = args.strip()
    session.inject_system(f"[Topic changed to: {session.topic}]")
    print(f"  Topic set: {session.topic}")


@registry.register("/start", "Begin auto-discussion (models talk to each other)")
def cmd_start(session: "ChatSession", args: str):
    if not session.active_providers:
        print("  No models in session. Use /add to add one.")
        return
    session.auto_mode = True
    print("  Auto-discussion started. Type /stop to pause.")


@registry.register("/stop", "Pause auto-discussion, return control to user")
def cmd_stop(session: "ChatSession", args: str):
    session.auto_mode = False
    print("  Auto-discussion paused.")


@registry.register("/add", "Add a configured model to the session")
def cmd_add(session: "ChatSession", args: str):
    available = [
        m for m in session.config_manager.models
        if m["name"] not in [p.name for p in session.active_providers]
    ]
    if not available:
        print("  All configured models are already in the session.")
        print("  Use the main menu to configure new models.")
        return
    print("\n  Available models to add:")
    for i, m in enumerate(available, 1):
        print(f"    {i}. {m['name']} ({m['provider']}/{m['model_id']})")
    raw = input("  Enter number to add (or blank to cancel): ").strip()
    if not raw:
        return
    try:
        idx = int(raw) - 1
        model_cfg = available[idx]
        session.add_model(model_cfg)
        print(f"  Added '{model_cfg['name']}' to the session.")
    except (ValueError, IndexError):
        print("  Invalid selection.")


@registry.register("/remove", "Remove a model from the current session")
def cmd_remove(session: "ChatSession", args: str):
    if not session.active_providers:
        print("  No models in session.")
        return
    print("\n  Active models:")
    for i, p in enumerate(session.active_providers, 1):
        print(f"    {i}. {p.name}")
    raw = input("  Enter number to remove (or blank to cancel): ").strip()
    if not raw:
        return
    try:
        idx = int(raw) - 1
        removed = session.active_providers.pop(idx)
        print(f"  Removed '{removed.name}' from session.")
    except (ValueError, IndexError):
        print("  Invalid selection.")


@registry.register("/models", "List models currently in the session")
def cmd_models(session: "ChatSession", args: str):
    if not session.active_providers:
        print("  No models in session.")
        return
    print("\n  Active models:")
    for i, p in enumerate(session.active_providers, 1):
        marker = "  >>>" if p.name == session.current_speaker else "     "
        print(f"{marker} {i}. {p}")
    print()


@registry.register("/history", "Show the full conversation history")
def cmd_history(session: "ChatSession", args: str):
    if not session.history:
        print("  No messages yet.")
        return
    print()
    for msg in session.history:
        role = msg["role"].upper()
        content = msg["content"]
        # Show speaker name if stored in metadata
        speaker = msg.get("_speaker", role)
        print(f"  [{speaker}] {content}\n")


@registry.register("/clear", "Clear conversation history (keeps models)")
def cmd_clear(session: "ChatSession", args: str):
    confirm = input("  Clear all conversation history? [y/N]: ").strip().lower()
    if confirm == "y":
        session.history.clear()
        print("  History cleared.")


@registry.register("/save", "Save conversation to a JSON file")
def cmd_save(session: "ChatSession", args: str):
    if not session.history:
        print("  Nothing to save.")
        return
    filename = args.strip() or f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    data = {
        "topic": session.topic,
        "models": [p.name for p in session.active_providers],
        "history": [
            {k: v for k, v in msg.items() if not k.startswith("_")}
            for msg in session.history
        ],
        "saved_at": datetime.now().isoformat(),
    }
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    print(f"  Saved to {filename}")


@registry.register("/quit", "Exit the chat session")
def cmd_quit(session: "ChatSession", args: str):
    session.running = False


@registry.register("/exit", "Exit the chat session")
def cmd_exit(session: "ChatSession", args: str):
    session.running = False
