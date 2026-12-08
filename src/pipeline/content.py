from collections.abc import Mapping


def message_content_to_text(content: object) -> str:
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = [
            part if isinstance(part, str) else part.get("text")
            for part in content
            if isinstance(part, str)
            or isinstance(part, Mapping)
            and isinstance(part.get("text"), str)
        ]
        if text_parts:
            return "\n".join(text_parts)
        raise ValueError("Message content did not contain any text.")

    raise TypeError(
        f"Expected message content to be a string or list, got {type(content).__name__}."
    )
