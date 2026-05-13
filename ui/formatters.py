from pprint import pformat


def response_to_markdown(response: dict) -> str:
    if "answer" in response:
        lines = [response["answer"]]
        if response.get("confidence"):
            lines.append(f"\nConfidence: `{response['confidence']}`")
        if response.get("sources"):
            lines.append("\nSources:")
            for source in response["sources"]:
                page = source.get("page")
                page_text = f", page {page}" if page is not None else ""
                lines.append(f"- {source.get('source', 'unknown')}{page_text}")
        if response.get("suggested_next_steps"):
            lines.append("\nNext steps:")
            lines.extend(f"- {step}" for step in response["suggested_next_steps"])
        return "\n".join(lines)

    if "summary" in response:
        lines = [f"### {response.get('topic', 'Summary')}", response["summary"]]
        if response.get("key_points"):
            lines.append("\nKey points:")
            lines.extend(f"- {point}" for point in response["key_points"])
        return "\n".join(lines)

    if "questions" in response:
        lines = [f"### Quiz: {response.get('topic', 'Course material')}"]
        for index, item in enumerate(response["questions"], start=1):
            lines.append(f"\n**{index}. {item.get('question', '')}**")
            for choice in item.get("choices", []):
                lines.append(f"- {choice}")
            lines.append("\n<details>")
            lines.append("<summary>Show answer</summary>\n")
            lines.append(f"**Answer:** `{item.get('correct_answer', '')}`")
            lines.append(f"\n**Explanation:** {item.get('explanation', '')}")
            lines.append("</details>")
        return "\n".join(lines)

    if "flashcards" in response:
        lines = [f"### Flashcards: {response.get('topic', 'Course material')}"]
        for card in response["flashcards"]:
            lines.append(f"\n**{card.get('id', '')} | {card.get('front', '')}**")
            lines.append(card.get("back", ""))
        return "\n".join(lines)

    if "wikipedia_summary" in response:
        return (
            f"### External explanation: {response.get('topic', '')}\n\n"
            f"**Wikipedia:** {response.get('wikipedia_summary', '')}\n\n"
            f"**Dictionary:** {response.get('dictionary_definition', '')}\n\n"
            f"{response.get('note', '')}"
        )

    if "approved" in response:
        return (
            f"Action: `{response.get('action', '')}`\n\n"
            f"Approved: `{response.get('approved')}`\n\n"
            f"{response.get('message', '')}"
        )

    return f"```python\n{pformat(response)}\n```"
