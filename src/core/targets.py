"""Helpers around the engine's Plan/Target output.

The engine already says which streams a container can carry and which it
drops. Screens use that instead of guessing or silently dropping streams.
"""

from __future__ import annotations


def plan_for(controller):
    state = controller.state
    if state.targets is not None:
        return state.targets
    if not state.media_path:
        return None
    return controller.engine.targets(state.media_path)


def target_list(controller) -> list:
    plan = plan_for(controller)
    return list(getattr(plan, "targets", []) or [])


def dropped_stream_types(target) -> list[str]:
    types: list[str] = []
    for stream in getattr(target, "streams", []) or []:
        if getattr(stream, "action", "") == "drop":
            media = str(getattr(stream, "media_type", "") or getattr(stream, "type", ""))
            if media and media not in types:
                types.append(media)
    return types


def dropped_stream_count(target) -> int:
    return sum(
        1
        for stream in getattr(target, "streams", []) or []
        if getattr(stream, "action", "") == "drop"
    )


def notes(target) -> list[str]:
    return list(getattr(target, "notes", []) or [])


def carries_all(target) -> bool:
    return not dropped_stream_types(target)


def target_extension(target) -> str:
    return getattr(target, "extension", "") or (
        target.extensions[0] if getattr(target, "extensions", None) else "mkv"
    )


def codec_from_args(target, media: str) -> str | None:
    """Read -c:v / -c:a / -c:s from the target's generated args."""
    flag = {"video": "-c:v", "audio": "-c:a", "subtitle": "-c:s"}.get(media)
    if flag is None:
        return None
    args = list(getattr(target, "args", []) or [])
    for index, value in enumerate(args[:-1]):
        if value == flag:
            return args[index + 1]
    return None


def default_target(controller, targets: list):
    source_format = getattr(plan_for(controller), "source_format", "")
    for target in targets:
        if target.format == source_format and target.fidelity == "copy":
            return target
    for target in targets:
        if target.fidelity == "copy":
            return target
    return targets[0] if targets else None


def target_by_index(controller, targets: list, index: int):
    if not targets:
        return None
    return targets[index] if 0 <= index < len(targets) else targets[0]
