"""
Flow control for the group chat.

Models signal who speaks next by appending a directive on its own line:

    NEXT: <model_name>   — pass to a specific participant
    NEXT: user           — request user input

The directive is stripped from the visible response before display.
If no directive is found, round-robin rotation is used.
"""

import re

_NEXT_PATTERN = re.compile(r"(?m)^NEXT:\s*(.+?)\s*$")


def parse_next(response: str) -> tuple[str, str | None]:
    """
    Parse the NEXT: directive from the response text.

    Returns:
        (cleaned_response, next_speaker_name | None)
        next_speaker_name is None when no directive was found.
    """
    match = _NEXT_PATTERN.search(response)
    if match:
        next_speaker = match.group(1)
        cleaned = _NEXT_PATTERN.sub("", response).rstrip()
        return cleaned, next_speaker
    return response, None


def round_robin_next(current_name: str, participants: list[str]) -> str:
    """Return the next participant name in round-robin order."""
    if not participants:
        return "user"
    try:
        idx = participants.index(current_name)
        return participants[(idx + 1) % len(participants)]
    except ValueError:
        return participants[0]


def resolve_next(
    response: str,
    current_name: str,
    model_names: list[str],
    auto_mode: bool,
) -> tuple[str, str]:
    """
    Given a raw response, determine the next speaker and return
    (cleaned_response, next_speaker).

    In auto_mode the result may be another model; otherwise it falls
    back to "user" unless the model explicitly passes to another model.
    """
    cleaned, directive = parse_next(response)

    if directive is None:
        if auto_mode:
            next_speaker = round_robin_next(current_name, model_names)
        else:
            next_speaker = "user"
    else:
        lower = directive.lower()
        if lower == "user":
            next_speaker = "user"
        else:
            # Case-insensitive match against known model names
            match = next(
                (n for n in model_names if n.lower() == lower),
                None,
            )
            next_speaker = match if match else "user"

    return cleaned, next_speaker
