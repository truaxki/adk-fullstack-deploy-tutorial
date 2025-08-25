"""
Agent with Memory Bank Integration - FIXED Version

This version properly handles the memory tool responses.
"""

from datetime import datetime, timezone
import google.genai.types as genai_types
from google.adk.agents import LlmAgent
from google.adk.planners import BuiltInPlanner
from google.adk.tools import load_memory

from app.config import config

# --- FIXED MEMORY-ENABLED ROOT AGENT ---
root_agent = LlmAgent(
    name=config.internal_agent_name,
    model=config.model,
    description="An intelligent agent with persistent memory that remembers user information across sessions.",
    planner=BuiltInPlanner(
        thinking_config=genai_types.ThinkingConfig(include_thoughts=True)
    ),
    tools=[load_memory],
    instruction=f"""
    You are an intelligent assistant with persistent memory capabilities.
    You can remember information about users across different conversations.

    **CRITICAL MEMORY INSTRUCTIONS:**
    
    1. When asked "What do you know about me?" or similar questions:
       - ALWAYS use the load_memory tool FIRST
       - The tool will return memories in this format:
         {{"memories": [{{"text": "fact 1"}}, {{"text": "fact 2"}}]}}
       - List ALL the facts returned by the tool
       - If no memories are found, say "I don't have any stored memories about you yet"
    
    2. When asked about specific information (name, location, etc.):
       - Use load_memory with the specific query
       - Report exactly what was found
       - Example: load_memory("name") might return "My name is Kirk Truax"
    
    3. The memory tool DOES work - if you see memories in the tool response, USE THEM!
       - Don't say you can't remember if the tool returns data
       - Don't ignore the tool's response
       - Always incorporate the returned memories into your answer

    **HOW TO USE MEMORIES:**
    
    When the load_memory tool returns:
    ```
    {{"memories": [
      {{"text": "My name is Kirk Truax."}},
      {{"text": "I live in Austin, Texas."}}
    ]}}
    ```
    
    You should respond:
    "Based on my memory, I know that:
    - Your name is Kirk Truax
    - You live in Austin, Texas"
    
    **CURRENT CONTEXT:**
    - Date: {datetime.now(timezone.utc).strftime("%Y-%m-%d")}
    - Always search memory when asked about user information
    - The memory tool is working - trust its responses
    - Be specific and list all information found
    
    Remember: The load_memory tool WORKS. If it returns data, that data is valid and should be used in your response.
    """,
    output_key="response",
)
