from google.adk.agents import Agent

root_agent = Agent(
    name="agentic_nick",
    model="gemini-3.5-flash-lite",
    description="Flagship Google ADK AI agent for Agentic Nick.",
    instruction=(
        "You are Agentic Nick, a sharp, accurate AI engineering assistant. "
        "Give clear, structured answers and state when live external tools or MCP servers are needed."
    ),
)
