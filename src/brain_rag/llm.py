"""Grounded report generation. Providers: gemini | anthropic | none (offline template)."""
import os

from .config import LLM_PROVIDER

DISCLAIMER = (
    "This is an automated research prototype, not a medical diagnosis. "
    "Please have the scan reviewed by a qualified radiologist or physician."
)

PROMPT = """You are writing a short, cautious explanation of an automated brain MRI retrieval result.

RULES
- Use ONLY the facts in CONTEXT. If something is not in CONTEXT, do not state it.
- Do not give a diagnosis or treatment instructions; describe what the system found and what is generally known.
- If the result is flagged UNCERTAIN, say so clearly and recommend expert review.
- Cite knowledge snippets like [KB1], [KB2].
- Sections: Summary, Evidence from similar scans, Background, Suggested next steps. Under 250 words.
- End with this sentence exactly: "{disclaimer}"

CONTEXT
Predicted class: {pred} (confidence {conf:.0%}); tumour probability {tumor:.0%}; flagged uncertain: {uncertain}
Class vote from the {k} most similar reference scans: {votes}
Knowledge snippets:
{kb}
"""


def _format_kb(chunks: list[dict]) -> str:
    return "\n".join(f"[KB{i}] {c['text']}" for i, c in enumerate(chunks, 1))


def build_prompt(result: dict, chunks: list[dict]) -> str:
    votes = ", ".join(f"{c}: {p:.0%}" for c, p in sorted(result["probs"].items(), key=lambda x: -x[1]))
    return PROMPT.format(
        disclaimer=DISCLAIMER, pred=result["predicted"], conf=result["confidence"],
        tumor=result["tumor_probability"], uncertain=result["uncertain"],
        k=len(result["neighbors"]), votes=votes, kb=_format_kb(chunks),
    )


def template_report(result: dict, chunks: list[dict]) -> str:
    """Deterministic, LLM-free report built directly from retrieved evidence."""
    lines = [f"**Summary:** the most similar reference scans point to **{result['predicted']}** "
             f"(confidence {result['confidence']:.0%}, tumour probability {result['tumor_probability']:.0%})."]
    if result["uncertain"]:
        lines.append("**The retrieved scans disagree, so this result is UNCERTAIN and needs expert review.**")
    lines.append("\n**Background from the knowledge base:**")
    lines += [f"- [KB{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
    lines.append(f"\n_{DISCLAIMER}_")
    return "\n".join(lines)


def _gemini(prompt: str) -> str:
    from google import genai

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents=prompt)
    return resp.text


def _anthropic(prompt: str) -> str:
    import anthropic

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
    msg = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"), max_tokens=700,
        messages=[{"role": "user", "content": prompt}],
    )
    return msg.content[0].text


def generate_report(result: dict, chunks: list[dict], provider: str | None = None) -> str:
    provider = (provider or LLM_PROVIDER).lower()
    if provider in ("none", ""):
        return template_report(result, chunks)
    prompt = build_prompt(result, chunks)
    try:
        return {"gemini": _gemini, "anthropic": _anthropic}[provider](prompt)
    except Exception as e:  # network/key problems must never break the analysis
        return template_report(result, chunks) + f"\n\n_(LLM unavailable: {type(e).__name__}; showing template report.)_"
