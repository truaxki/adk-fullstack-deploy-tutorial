"""
Agent with Memory Bank Integration - Production Version

This is the enhanced version of your agent with Memory Bank capabilities.
Deploy this to enable persistent memory across sessions.
"""

from datetime import datetime, timezone
import google.genai.types as genai_types
from google.adk.agents import LlmAgent
from google.adk.planners import BuiltInPlanner
from google.adk.tools import load_memory  # Add memory tool

from app.config import config

# --- MEMORY-ENABLED ROOT AGENT ---
root_agent = LlmAgent(
    name=config.internal_agent_name,
    model=config.model,
    description="An intelligent assistant with memory capabilities.",
    planner=BuiltInPlanner(
        thinking_config=genai_types.ThinkingConfig(include_thoughts=True)
    ),
    # ADD THE MEMORY TOOL HERE
    tools=[load_memory],  # This enables memory search capability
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
