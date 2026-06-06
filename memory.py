"""
memory.py — Hindsight Agent Memory Integration
"""

import os
import requests
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

HINDSIGHT_API_KEY  = os.getenv("HINDSIGHT_API_KEY")
HINDSIGHT_BANK_ID  = os.getenv("HINDSIGHT_BANK_ID", "ott-intel-bank")
HINDSIGHT_BASE_URL = os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.vectorize.io")

def get_headers():
    return {
        "Authorization": f"Bearer {os.getenv('HINDSIGHT_API_KEY')}",
        "Content-Type": "application/json"
    }

def retain(content: str, metadata: dict = None):
    """Store information into agent long-term memory."""
    try:
        payload = {
            "items": [{
                "content": content,
                "metadata": metadata or {
                    "source": "ott-intel-agent",
                    "timestamp": datetime.now().isoformat()
                }
            }]
        }
        response = requests.post(
            f"{HINDSIGHT_BASE_URL}/v1/memory/{HINDSIGHT_BANK_ID}/retain",
            json=payload,
            headers=get_headers(),
            timeout=15
        )
        if response.status_code in [200, 201]:
            return {"success": True, "message": "Memory retained successfully."}
        else:
            return {"success": False, "message": f"Error {response.status_code}: {response.text}"}
    except Exception as e:
        return {"success": False, "message": str(e)}


def recall(query: str, top_k: int = 5):
    """Search agent memory for relevant past information."""
    try:
        response = requests.post(
            f"{HINDSIGHT_BASE_URL}/v1/memory/{HINDSIGHT_BANK_ID}/recall",
            json={"query": query, "top_k": top_k},
            headers=get_headers(),
            timeout=15
        )
        if response.status_code == 200:
            data    = response.json()
            results = data.get("results", [])
            return {"success": True, "results": results, "count": len(results)}
        else:
            return {"success": False, "results": [], "message": f"Error {response.status_code}"}
    except Exception as e:
        return {"success": False, "results": [], "message": str(e)}


def reflect(query: str):
    """Generate intelligent answer using stored memories."""
    try:
        response = requests.post(
            f"{HINDSIGHT_BASE_URL}/v1/memory/{HINDSIGHT_BANK_ID}/reflect",
            json={"query": query},
            headers=get_headers(),
            timeout=20
        )
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "answer": data.get("text", "No answer generated."),
                "memories_used": data.get("memories_used", 0)
            }
        else:
            return {"success": False, "answer": f"Error {response.status_code}", "memories_used": 0}
    except Exception as e:
        return {"success": False, "answer": str(e), "memories_used": 0}


def retain_alert(platform, title, summary, impact, category):
    """Save a competitive alert into agent memory."""
    content = (
        f"OTT Alert — {platform}: {title}. "
        f"Details: {summary}. "
        f"Impact: {impact}. "
        f"Category: {category}. "
        f"Date: {datetime.now().strftime('%Y-%m-%d')}."
    )
    return retain(content, {
        "platform": platform,
        "impact": impact,
        "category": category,
        "type": "ott_alert",
        "date": datetime.now().isoformat()
    })


def get_platform_history(platform_name):
    """Retrieve full history of a platform from memory."""
    result = recall(f"{platform_name} OTT platform pricing content alerts changes")
    if result["success"] and result["results"]:
        return [r.get("text", r.get("content", "")) for r in result["results"]]
    return []


def get_trend_analysis():
    """Reflect over all stored memories for OTT market trends."""
    return reflect(
        "Based on all stored OTT alerts and observations, "
        "what are the major trends in India's OTT market? "
        "Which platforms are most aggressive? "
        "What should a new OTT platform focus on to win?"
    )


def check_memory_connection():
    """
    Check if Hindsight memory is reachable.
    Tries multiple endpoint formats to handle API differences.
    """
    if not HINDSIGHT_API_KEY or HINDSIGHT_API_KEY == "your_hindsight_api_key_here":
        return False

    # Try recall endpoint
    try:
        response = requests.post(
            f"{HINDSIGHT_BASE_URL}/v1/memory/{HINDSIGHT_BANK_ID}/recall",
            json={"query": "test", "top_k": 1},
            headers=get_headers(),
            timeout=10
        )
        if response.status_code in [200, 201, 404]:
            return True
    except Exception:
        pass

    # Try base endpoint
    try:
        response = requests.get(
            f"{HINDSIGHT_BASE_URL}/v1/memory/{HINDSIGHT_BANK_ID}",
            headers=get_headers(),
            timeout=10
        )
        if response.status_code in [200, 201, 404]:
            return True
    except Exception:
        pass

    return False