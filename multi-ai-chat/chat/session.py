"""
ChatSession: the core of the multi-AI group chat.

Manages:
- Active provider list
- Shared conversation history
- System prompt construction
- The main run loop (auto + manual modes)
- Slash command dispatch
"""

from __future__ import annotations

from providers import AIProvider, create_provider
from config import ConfigManager
from .flow_control import resolve_next
from .commands import registry as cmd_registry

# Maximum consecutive model turns before forcing user input
MAX_AUTO_TURNS = 50

GROUP_CHAT_SYSTEM_TEMPLATE = """\
You are {name}, participating in a multi-AI group chat alongside other AI models and a human user.

Participants in this session:
{participant_list}

Rules for this conversation:
1. Stay in character as {name}. Be collaborative and constructive.
2. Read all previous messages carefully before responding.
3. At the end of your message you MAY include a flow-control directive on its own line:
     NEXT: <participant_name>   — pass the turn to a specific participant
     NEXT: user                 — ask the human user for input
   If you omit the directive, the next participant in rotation will speak automatically.
4. Keep responses focused and reasonably concise.
5. Current topic: {topic}
"""


class ChatSession:
    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        self.active_providers: list[AIProvider] = []
        self.history: list[dict] = []
        self.topic: str = "(no topic set — use /topic to set one)"
        self.auto_mode: bool = False
        self.running: bool = True
        self.current_speaker: str = "user"

    # ------------------------------------------------------------------
    # Provider management
    # ------------------------------------------------------------------

    def add_model(self, model_cfg: dict):
        provider = create_provider(model_cfg)
        self.active_providers.append(provider)

    def load_all_configured_models(self):
        """Add every model from config into the session."""
        for m in self.config_manager.models:
            try:
                self.add_model(m)
                print(f"  Loaded model: {m['name']}")
            except Exception as e:
                print(f"  Warning: could not load '{m['name']}': {e}")

    # ------------------------------------------------------------------
    # Prompt building
    # ------------------------------------------------------------------

    def _system_prompt_for(self, provider: AIProvider) -> str:
        participant_list = "\n".join(
            f"  - {p.name} ({p.provider_type}/{p.model_id})"
            for p in self.active_providers
        )
        participant_list += "\n  - user (the human)"
        return GROUP_CHAT_SYSTEM_TEMPLATE.format(
            name=provider.name,
            participant_list=participant_list,
            topic=self.topic,
        )

    def _history_for_api(self) -> list[dict]:
        """Return history in the standard {role, content} format, stripping metadata."""
        return [{"role": m["role"], "content": m["content"]} for m in self.history]

    # ------------------------------------------------------------------
    # History helpers
    # ------------------------------------------------------------------

    def inject_system(self, text: str):
        """Inject a system-style notice into the visible history."""
        self.history.append({"role": "user", "content": f"[SYSTEM] {text}", "_speaker": "SYSTEM"})

    def _append(self, role: str, content: str, speaker: str):
        self.history.append({"role": role, "content": content, "_speaker": speaker})

    # ------------------------------------------------------------------
    # Dispatch one AI turn
    # ------------------------------------------------------------------

    def _run_model_turn(self, provider: AIProvider) -> str:
        """Send the current history to the provider and return the next speaker."""
        print(f"\n  [{provider.name}] thinking...", end="\r")
        try:
            raw_response = provider.send_message(
                self._history_for_api(),
                self._system_prompt_for(provider),
            )
        except Exception as e:
            print(f"\n  [{provider.name}] ERROR: {e}")
            return "user"

        model_names = [p.name for p in self.active_providers]
        cleaned, next_speaker = resolve_next(
            raw_response, provider.name, model_names, self.auto_mode
        )

        print(f"\n  [{provider.name}]:\n  {cleaned.replace(chr(10), chr(10) + '  ')}\n")
        self._append("assistant", cleaned, provider.name)
        return next_speaker

    # ------------------------------------------------------------------
    # Main run loop
    # ------------------------------------------------------------------

    def run(self):
        if not self.active_providers:
            print("  No models in session. Use /add to add a model.")
            return

        self.running = True
        self.current_speaker = "user"
        auto_turn_count = 0

        print("\n  === Chat session started ===")
        print("  Type /help for commands. Type your message and press Enter.")
        if self.topic:
            print(f"  Topic: {self.topic}")
        print()

        while self.running:
            if self.current_speaker == "user" or not self.auto_mode:
                # Prompt the user
                try:
                    user_input = input("  You: ").strip()
                except (EOFError, KeyboardInterrupt):
                    print()
                    break

                if not user_input:
                    continue

                # Slash command?
                if cmd_registry.is_command(user_input):
                    cmd_registry.dispatch(self, user_input)
                    if not self.running:
                        break
                    # After /start, the first turn goes to the first model
                    if self.auto_mode and self.current_speaker == "user":
                        self.current_speaker = self.active_providers[0].name
                    continue

                # Regular user message → add to history
                self._append("user", user_input, "user")
                auto_turn_count = 0

                # Pass to first model (or last targeted speaker)
                if not self.active_providers:
                    continue
                self.current_speaker = self.active_providers[0].name

            # AI turn
            provider = next(
                (p for p in self.active_providers if p.name == self.current_speaker),
                None,
            )
            if provider is None:
                self.current_speaker = "user"
                continue

            next_speaker = self._run_model_turn(provider)
            self.current_speaker = next_speaker
            auto_turn_count += 1

            # Safety: force user input after too many consecutive AI turns
            if auto_turn_count >= MAX_AUTO_TURNS:
                print(f"  [Reached {MAX_AUTO_TURNS} consecutive AI turns — returning to user]")
                self.current_speaker = "user"
                auto_turn_count = 0

            # In manual mode, always return to user after one AI turn
            if not self.auto_mode:
                self.current_speaker = "user"

        print("\n  === Session ended ===\n")
