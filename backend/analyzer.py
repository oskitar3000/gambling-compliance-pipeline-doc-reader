import json
import re
import os

import anthropic
from dotenv import load_dotenv

from schemas import DOCUMENT_SCHEMAS

load_dotenv()

client = anthropic.Anthropic()

# Large, stable system prompt — cached on every request via cache_control.
# The gambling industry compliance context and extraction rules never change
# between requests, so this is a strong candidate for prompt caching.
_SYSTEM_PROMPT = """\
You are an expert compliance analyst specialising in the gambling industry. \
Your sole task is to extract structured data from compliance documents and return it as JSON.

Guidelines:
- Extract only information that is explicitly present in the document text.
- Use null for any field that is absent, ambiguous, or unreadable.
- Normalise dates to YYYY-MM-DD format where possible.
- Include currency symbols with monetary amounts (e.g. "£12,500" or "€5,000/month").
- For fields that expect a list (flags, parties, key_clauses), always return a JSON array \
of strings, even if there is only one item.
- Return a single, valid JSON object — no markdown fences, no commentary, no extra keys.
- Do not infer, guess, or fabricate information that is not stated in the document.
- Preserve the exact field names specified in the extraction schema.\
"""


def analyze_document(text: str, doc_type: str) -> dict:
    """
    Send extracted document text to Claude and return structured JSON data.

    Args:
        text: Plain text extracted from the document (via OCR or PDF parsing).
        doc_type: One of the keys in DOCUMENT_SCHEMAS.

    Returns:
        Dict containing the extracted fields for the given document type.

    Raises:
        ValueError: If doc_type is unknown or the model response cannot be parsed as JSON.
    """
    if doc_type not in DOCUMENT_SCHEMAS:
        raise ValueError(
            f"Unknown document type '{doc_type}'. "
            f"Valid types: {list(DOCUMENT_SCHEMAS.keys())}"
        )

    schema = DOCUMENT_SCHEMAS[doc_type]
    fields_block = "\n".join(
        f"  - {field}: {description}"
        for field, description in schema["fields"].items()
    )

    user_message = (
        f"Document type: {schema['name']}\n\n"
        f"Fields to extract:\n{fields_block}\n\n"
        f"Return a JSON object with exactly these keys: "
        f"{json.dumps(list(schema['fields'].keys()))}\n\n"
        f"Document text:\n---\n{text}\n---"
    )

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        system=[
            {
                "type": "text",
                "text": _SYSTEM_PROMPT,
                # Cache the system prompt — it is identical on every request,
                # so after the first call subsequent calls read from cache at
                # ~10% of the normal input-token cost.
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": user_message}],
    )

    return _parse_json_response(response.content[0].text)


def _parse_json_response(text: str) -> dict:
    """
    Extract a JSON object from Claude's response.

    Handles optional markdown code fences (```json ... ```) that the model may
    occasionally emit despite the instruction to return raw JSON.
    """
    text = text.strip()

    # Strip markdown fences if present
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if fenced:
        text = fenced.group(1).strip()

    # Direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Fallback: find the outermost JSON object
    obj_match = re.search(r"\{[\s\S]*\}", text)
    if obj_match:
        try:
            return json.loads(obj_match.group())
        except json.JSONDecodeError:
            pass

    raise ValueError(
        f"Claude returned a response that could not be parsed as JSON. "
        f"Raw response (first 300 chars): {text[:300]}"
    )
