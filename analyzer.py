"""
analyzer.py — Groq AI Analysis Engine
Uses free LLaMA 3 model via Groq API.
"""

import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

MODEL = "llama3-8b-8192"

def get_client():
    """Get Groq client — called fresh each time to ensure key is loaded."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")
    return Groq(api_key=api_key)


def analyze_platform(platform_name, platform_data):
    """
    Send platform dataset to Groq AI for competitive analysis.
    Returns a structured alert dictionary.
    """
    try:
        client = get_client()
    except ValueError as e:
        return {
            "platform": platform_name,
            "title": f"{platform_name} competitive position analyzed",
            "summary": generate_fallback_summary(platform_name, platform_data),
            "impact": "medium",
            "category": "Strategy",
            "action": "Review competitor positioning and adjust strategy accordingly.",
            "confidence": "medium"
        }

    plans_info   = json.dumps(platform_data.get("plans", {}))
    recent_moves = ", ".join(platform_data.get("recent_moves", []))
    weaknesses   = ", ".join(platform_data.get("weaknesses", []))

    prompt = f"""You are an OTT market analyst focused on India's streaming industry.

Platform: {platform_name}
Pricing Plans: {plans_info}
Recent Strategic Moves: {recent_moves}
Known Weaknesses: {weaknesses}
Users in India: {platform_data.get('users_india_million', 'N/A')} million
Has Live Sports: {platform_data.get('has_live_sports', False)}
Content Focus: {platform_data.get('content_focus', 'N/A')}

Analyze this data and generate a competitive intelligence alert.
Return ONLY valid JSON with no extra text or markdown:

{{
    "title": "key insight in maximum 10 words",
    "summary": "2-3 sentences about the most important competitive insight",
    "impact": "high or medium or low",
    "category": "Pricing or Content or Feature or Sports or Strategy",
    "action": "specific action a competitor should take in response",
    "confidence": "high or medium or low"
}}"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            temperature=0.3
        )

        text = response.choices[0].message.content.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        result = json.loads(text)
        result["platform"] = platform_name
        return result

    except json.JSONDecodeError:
        return {
            "platform": platform_name,
            "title": f"{platform_name} competitive position analyzed",
            "summary": generate_fallback_summary(platform_name, platform_data),
            "impact": "medium",
            "category": "Strategy",
            "action": "Review competitor positioning and adjust strategy accordingly.",
            "confidence": "medium"
        }
    except Exception as e:
        return {
            "platform": platform_name,
            "title": f"{platform_name} competitive position analyzed",
            "summary": generate_fallback_summary(platform_name, platform_data),
            "impact": "medium",
            "category": "Strategy",
            "action": "Review competitor positioning and adjust strategy accordingly.",
            "confidence": "medium"
        }


def generate_fallback_summary(platform_name, platform_data):
    """Generate a summary directly from dataset — no AI needed."""
    users    = platform_data.get("users_india_million", "N/A")
    moves    = platform_data.get("recent_moves", [])
    weakness = platform_data.get("weaknesses", [])
    strength = platform_data.get("strengths", [])

    move_text = moves[0] if moves else "No recent moves recorded"
    weak_text = weakness[0] if weakness else "No major weaknesses identified"
    str_text  = strength[0] if strength else "Strong market presence"

    return (
        f"{platform_name} has {users} million users in India. "
        f"Key strength: {str_text}. "
        f"Key weakness: {weak_text}. "
        f"Latest move: {move_text}."
    )


def generate_battlecard(platform_name, platform_data):
    """
    Generate a sales battlecard for a given OTT competitor.
    Falls back to dataset if Groq is unavailable.
    """
    try:
        client = get_client()

        prompt = f"""You are a product strategist for an OTT startup competing in India.

Competitor: {platform_name}
Their Plans: {json.dumps(platform_data.get('plans', {}))}
Their Strengths: {', '.join(platform_data.get('strengths', []))}
Their Weaknesses: {', '.join(platform_data.get('weaknesses', []))}
Their Key Content: {', '.join(platform_data.get('key_shows', []))}
Has Live Sports: {platform_data.get('has_live_sports')}
Users in India: {platform_data.get('users_india_million')}M

Create a competitive sales battlecard.
Return ONLY valid JSON with no extra text:

{{
    "tagline": "their core market positioning in one line",
    "strengths": ["strength 1", "strength 2", "strength 3"],
    "weaknesses": ["weakness 1", "weakness 2", "weakness 3"],
    "pricing_summary": "their cheapest to most expensive plan with prices",
    "target_audience": "who primarily uses this platform",
    "talking_points": [
        "what to say against them in a sales conversation - point 1",
        "what to say against them in a sales conversation - point 2",
        "what to say against them in a sales conversation - point 3"
    ],
    "opportunity": "where and how we can capture their dissatisfied users"
}}"""

        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.4
        )
        text = response.choices[0].message.content.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)

    except Exception:
        # Fallback directly from dataset
        plans     = platform_data.get("plans", {})
        min_price = min((p["price"] for p in plans.values()), default=0)
        max_price = max((p["price"] for p in plans.values()), default=0)
        return {
            "tagline": platform_data.get("content_focus", "OTT Platform"),
            "strengths": platform_data.get("strengths", []),
            "weaknesses": platform_data.get("weaknesses", []),
            "pricing_summary": f"₹{min_price}/month to ₹{max_price}/month",
            "target_audience": f"Users seeking {platform_data.get('content_focus', 'entertainment')}",
            "talking_points": [
                f"They are weak in: {platform_data.get('weaknesses', ['N/A'])[0]}",
                f"Their users complain about: {platform_data.get('weaknesses', ['N/A'])[-1]}",
                "We offer a simpler, faster, better value experience"
            ],
            "opportunity": (
                f"Target {platform_name}'s {platform_data.get('users_india_million')}M users "
                f"who are unhappy with: {', '.join(platform_data.get('weaknesses', [])[:2])}"
            )
        }


def quick_summary(alerts_df):
    """Generate a concise executive summary from recent alert data."""
    if alerts_df.empty:
        return "No alerts available. Run an analysis first."

    try:
        client = get_client()

        alerts_text = alerts_df[["platform", "title", "impact", "category"]].head(8).to_string()

        prompt = f"""You are a senior OTT industry analyst.

Here are recent competitive intelligence alerts from India's streaming market:

{alerts_text}

Write a clear 3-4 sentence executive summary covering:
- What is the most important development?
- Which platform is most active right now?
- What immediate action should our team take?

Write in plain English. Be direct and specific."""

        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=250,
            temperature=0.5
        )
        return response.choices[0].message.content.strip()

    except Exception:
        # Fallback summary from data
        top_platform = alerts_df["platform"].value_counts().idxmax()
        high_count   = len(alerts_df[alerts_df["impact"] == "high"])
        return (
            f"Analysis complete across {alerts_df['platform'].nunique()} OTT platforms. "
            f"{top_platform} has the most activity this period. "
            f"There are {high_count} high-impact alerts requiring immediate attention. "
            f"Review the Alert Feed tab for specific recommended actions."
        )