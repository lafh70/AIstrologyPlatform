"""AI interpretation service using OpenAI and Anthropic."""
import logging
from typing import Dict

logger = logging.getLogger(__name__)

DEFAULT_SYSTEM_PROMPT = (
    "Eres un astrólogo profesional con 20 años de experiencia. "
    "Proporcionas interpretaciones equilibradas, constructivas y personalizadas."
)


def _build_prompt(planet_data: Dict, houses: Dict, aspects: list) -> str:
    planet_lines = "\n".join(
        f"  {name}: {p['lon']:.2f}° {'(R)' if p.get('retrograde') else ''}"
        for name, p in planet_data.items()
    )
    angles = houses.get("angles", {})
    aspect_lines = "\n".join(
        f"  {a['planets'][0]} {a['name']} {a['planets'][1]} (orbe: {a['orb']:.1f}°)"
        for a in aspects[:10]
    )

    return f"""Analiza esta carta natal y proporciona una interpretación profesional:

PLANETAS:
{planet_lines}

CASAS:
  Ascendente: {angles.get('ascendant', 'N/A')}°
  Medio Cielo: {angles.get('midheaven', 'N/A')}°

ASPECTOS PRINCIPALES:
{aspect_lines}

Proporciona:
1. Síntesis del carácter y propósito de vida (2-3 párrafos)
2. Fortalezas principales (2-3 puntos)
3. Desafíos a trabajar (2-3 puntos)
4. Recomendaciones (1-2 párrafos)

Mantén un tono profesional, equilibrado y constructivo."""


def generate_interpretation(
    planet_data: Dict,
    houses: Dict,
    aspects: list,
    provider: str = "openai",
    model_version: str | None = None,
    openai_key: str = "",
    anthropic_key: str = "",
) -> Dict:
    """Generate AI interpretation from chart data. Returns text + metadata."""
    # Fall back to openai if anthropic is not configured
    if provider == "anthropic" and not anthropic_key:
        logger.warning("Anthropic key not configured, falling back to openai")
        provider = "openai"

    if provider == "openai" and not openai_key:
        raise ValueError("OPENAI_API_KEY is not configured")

    prompt = _build_prompt(planet_data, houses, aspects)

    if provider == "openai":
        return _call_openai(prompt, model_version or "gpt-4o", openai_key)
    elif provider == "anthropic":
        return _call_anthropic(prompt, model_version or "claude-sonnet-4-6", anthropic_key)
    else:
        raise ValueError(f"Unknown provider: {provider}")


def _call_openai(prompt: str, model: str, api_key: str) -> Dict:
    import openai  # lazy import — only when needed

    client = openai.OpenAI(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": DEFAULT_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=1500,
        )
        content = response.choices[0].message.content or ""
        usage = response.usage
        tokens = usage.total_tokens if usage else 0
        cost = tokens * 0.00003  # approximate GPT-4o pricing per token
        return {"text": content, "provider": "openai", "model": model, "tokens_used": tokens, "cost_usd": cost}
    except Exception as exc:
        logger.error("OpenAI interpretation error: %s", exc)
        raise


def _call_anthropic(prompt: str, model: str, api_key: str) -> Dict:
    import anthropic  # lazy import

    client = anthropic.Anthropic(api_key=api_key)
    try:
        response = client.messages.create(
            model=model,
            max_tokens=1500,
            system=DEFAULT_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.content[0].text if response.content else ""
        input_tokens = response.usage.input_tokens
        output_tokens = response.usage.output_tokens
        tokens = input_tokens + output_tokens
        cost = (input_tokens * 0.003 + output_tokens * 0.015) / 1000
        return {"text": content, "provider": "anthropic", "model": model, "tokens_used": tokens, "cost_usd": cost}
    except Exception as exc:
        logger.error("Anthropic interpretation error: %s", exc)
        raise
