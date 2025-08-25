"""
Simplified Agent with Memory - Minimal Working Version

Start with a simple agent that works, then gradually add complexity.
"""

from datetime import datetime, timezone
import google.genai.types as genai_types
from google.adk.agents import LlmAgent
from google.adk.planners import BuiltInPlanner
from google.adk.tools import load_memory

from app.config import config

# --- SIMPLIFIED MEMORY AGENT ---
root_agent = LlmAgent(
    name=config.internal_agent_name,
    model=config.model,
    description="An intelligent assistant with memory capabilities.",
    planner=BuiltInPlanner(
        thinking_config=genai_types.ThinkingConfig(include_thoughts=True)
    ),
    tools=[load_memory],
    instruction=f"""
    You are an intelligent assistant that can remember information about users.
    
    When asked about the user or what you know:
    1. Use the load_memory tool to search for information
    2. Report what you find in a clear, friendly way
    3. If no memories are found, say you don't have any stored information yet
    
    Current date: {datetime.now(timezone.utc).strftime("%Y-%m-%d")}
    
    Be helpful and use the memories to provide personalized responses.
    """,
    output_key="response",
)
