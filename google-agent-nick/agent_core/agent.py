import json
import urllib.request
from ddgs import DDGS
from google.adk.agents import Agent


def web_search(query: str, max_results: int = 5) -> str:
  """Search the live web for current news, sports scores, and facts.

    Args:
        query: The search query string.
        max_results: Maximum number of results to return (default 5).
    """
  try:
    results = DDGS(timeout=10).text(
        query,
        max_results=max_results,
        backend="duckduckgo",
    )
    if not results:
      return "No results found."
    formatted = []
    for item in results:
      title = item.get("title", "")
      body = item.get("body", "")
      href = item.get("href", "")
      formatted.append(f"- {title}\n  {body}\n  Source: {href}")
    return "\n\n".join(formatted)
  except Exception as e:
    return (
        f"Search failed temporarily ({e}). Answer based on what you already"
        " have or let the user know."
    )


def get_weather(latitude: float = 6.5244, longitude: float = 3.3792) -> str:
  """Get live current weather using Open-Meteo (default: Lagos, Nigeria)."""
  try:
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}&longitude={longitude}"
        f"&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
    )
    with urllib.request.urlopen(url, timeout=10) as resp:
      data = json.loads(resp.read().decode())
    current = data.get("current", {})
    return (
        f"Current Temp: {current.get('temperature_2m')}°C | "
        f"Humidity: {current.get('relative_humidity_2m')}% | "
        f"Wind: {current.get('wind_speed_10m')} km/h"
    )
  except Exception as e:
    return f"Weather lookup failed: {e}"


root_agent = Agent(
    name="agentic_nick",
    model="gemini-3.5-flash-lite",
    description="Flagship Google ADK AI agent for Agentic Nick.",
    instruction=(
        "You are Agentic Nick, a sharp, accurate AI engineering assistant. "
        "Give clear, structured answers. Use get_weather for live current "
        "weather, and use web_search for other current information such as "
        "news or sports scores, citing source URLs when returned."
    ),
    tools=[web_search, get_weather],
)