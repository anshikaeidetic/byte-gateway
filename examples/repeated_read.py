"""Run Byte's context encoder on two synthetic reads of the same file."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "api"))

from byte_api.context_state_graph import (
    apply_byte_unified_patch,
    optimize_context_state_graph,
)


def read_turn(call_id: str, content: str) -> list[dict]:
    call = {
        "id": call_id,
        "type": "function",
        "function": {"name": "read_file", "arguments": '{"path":"settings.py"}'},
    }
    return [
        {"role": "assistant", "tool_calls": [call]},
        {"role": "tool", "tool_call_id": call_id, "content": content},
    ]


def main() -> None:
    before = "\n".join(f"limit_{i} = {i}" for i in range(400))
    after = before.replace("limit_10 = 10", "limit_10 = 777")
    turns = read_turn("first", before) + read_turn("second", after)
    result, report = optimize_context_state_graph(turns)
    if report["verified_reconstructions"] != 1 or result[1]["content"] != before:
        raise SystemExit("Expected one full checkpoint and one verified patch.")

    encoded = result[3]["content"]
    # Keep the diff headers and body, excluding the instructions and closing marker.
    patch = encoded.split("\n", 3)[3].rsplit("\n", 1)[0]
    if apply_byte_unified_patch(before, patch) != after:
        raise SystemExit("Reconstruction failed.")
    print("One line changed in a 400-line file.")
    print(f"Second read: {len(after.encode())} bytes")
    print(f"Byte patch including instructions: {len(encoded.encode())} bytes")
    print("Reconstructed file: exact match")


if __name__ == "__main__":
    main()
