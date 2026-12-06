
import json
import logging
import os

from dotenv import load_dotenv
from groq import AsyncGroq

load_dotenv()

logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

_client = None


def get_groq_client():

    global _client

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing from the .env file."
        )

    if _client is None:
        _client = AsyncGroq(
            api_key=GROQ_API_KEY
        )

    return _client


def prepare_evidence(symbol: str, articles: list):

    evidence = []

    for index, article in enumerate(articles, start=1):

        entities = article.get("entities") or []

        entity_information = []

        for entity in entities:
            entity_information.append({
                "name": entity.get("name"),
                "symbol": entity.get("symbol"),
                "sentiment_score": entity.get("sentiment_score")
            })

        evidence.append({
            "article_number": index,
            "title": article.get("title"),
            "description": article.get("description"),
            "snippet": article.get("snippet"),
            "source": article.get("source"),
            "published_at": article.get("published_at"),
            "url": article.get("url"),
            "entities": entity_information
        })

    return {
        "symbol": symbol,
        "articles": evidence
    }


def parse_analysis(response_text: str):

    try:
        result = json.loads(response_text)

    except json.JSONDecodeError as exc:
        raise ValueError(
            "Groq returned invalid JSON."
        ) from exc

    required_fields = [
        "overall_sentiment",
        "summary",
        "key_events",
        "possible_impact",
        "uncertainties",
        "article_assessments"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(
                f"Groq response is missing '{field}'."
            )

    valid_sentiments = {
        "positive",
        "negative",
        "neutral",
        "mixed",
        "insufficient_data"
    }

    if result["overall_sentiment"] not in valid_sentiments:
        raise ValueError("Groq returned an invalid sentiment.")

    if not isinstance(result["summary"], str):
        raise TypeError("Invalid summary format.")

    if not isinstance(result["possible_impact"], str):
        raise TypeError("Invalid possible impact format.")

    if not isinstance(result["key_events"], list):
        raise TypeError("Invalid key_events format.")

    if not isinstance(result["uncertainties"], list):
        raise TypeError("Invalid uncertainties format.")

    if not isinstance(result["article_assessments"], list):
        raise TypeError("Invalid article_assessments format.")

    return result


async def analyze_news(symbol: str, articles: list):

    if not articles:
        return {
            "overall_sentiment": "insufficient_data",
            "summary": "No news articles are available for analysis.",
            "key_events": [],
            "possible_impact": "Insufficient information.",
            "uncertainties": [
                "No recent news articles were found."
            ],
            "article_assessments": []
        }

    evidence = prepare_evidence(
        symbol=symbol,
        articles=articles
    )

    prompt = f"""
You are a financial news and sentiment analysis assistant.

Analyze the following stock-related news articles.

Stock symbol: {symbol}

News evidence:
{json.dumps(evidence, indent=2)}

Instructions:
1. Identify overall news sentiment.
2. Summarize important developments.
3. Identify key events affecting the company.
4. Explain possible impact on the stock.
5. Identify conflicting information, missing information,
   uncertainties and limitations.
6. Assess each article separately.
7. Use only the supplied evidence.
8. Never invent facts or guarantee stock movements.
9. Distinguish reported facts from interpretations.

Return valid JSON with exactly these fields:

{{
    "overall_sentiment": "positive | negative | neutral | mixed | insufficient_data",
    "summary": "Overall news summary",
    "key_events": ["Important event"],
    "possible_impact": "Possible impact",
    "uncertainties": ["Uncertainty or limitation"],
    "article_assessments": [
        {{
            "title": "Article title",
            "assessment": "Article assessment"
        }}
    ]
}}
"""

    client = get_groq_client()

    response = await client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You analyze financial news using only supplied evidence. "
                    "Return valid JSON without markdown."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_tokens=3000,
        response_format={"type": "json_object"}
    )

    response_text = response.choices[0].message.content

    if not response_text:
        raise RuntimeError("Groq returned an empty response.")

    return parse_analysis(response_text)
