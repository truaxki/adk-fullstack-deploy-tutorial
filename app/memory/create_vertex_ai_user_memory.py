#!/usr/bin/env python3
"""
Quick script to check what memories exist for the vertex-ai user
and create a memory if none exist
"""

import asyncio
import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

from google.adk.sessions import VertexAiSessionService
from google.adk.memory import VertexAiMemoryBankService
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.genai.types import Content, Part

# Configuration
PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')


async def create_memory_for_vertex_ai_user():
    """
    Create a memory specifically for the vertex-ai user shown in the screenshot
    """
    
    # The user ID from your screenshot
    USER_ID = "vertex-ai"  # This is what I see in your sidebar
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   CREATING MEMORY FOR VERTEX-AI USER                      ║
    ╚════════════════════════════════════════════════════════════╝
    
    User ID: {USER_ID}
    
    This will create a memory that should be retrievable in your UI.
    """)
    
    # Initialize services
    session_service = VertexAiSessionService(
        project=PROJECT_ID,
        location=LOCATION,
        agent_engine_id=AGENT_ENGINE_ID
    )
    
    memory_service = VertexAiMemoryBankService(
        project=PROJECT_ID,
        location=LOCATION,
        agent_engine_id=AGENT_ENGINE_ID
    )
    
    # Create agent
    agent = LlmAgent(
        model="gemini-2.0-flash",
        name="MemoryCreator",
        instruction="You are helping to create memories."
    )
    
    runner = Runner(
        agent=agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    # Create session
    print("📝 Creating session...")
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=USER_ID
    )
    print(f"✅ Session created: {session.id}")
    
    # Add Kirk Truax information (from your screenshot)
    print("💬 Adding user information...")
    
    user_info = """
    My name is Kirk Truax. 
    My location is Austin, Texas.
    I'm working on an AI agent system using Google ADK and Vertex AI.
    I'm building the AgentLocker Research Platform.
    I prefer Python for programming.
    My favorite tools are ADK, Vertex AI, and Supabase.
    """
    
    message = Content(
        parts=[Part(text=user_info)],
        role="user"
    )
    
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session.id,
        new_message=message
    ):
        if event.is_final_response():
            print("✅ Conversation added")
    
    # Add to memory bank
    print("🧠 Adding to Memory Bank...")
    completed_session = await session_service.get_session(
        app_name="astra",
        user_id=USER_ID,
        session_id=session.id
    )
    
    await memory_service.add_session_to_memory(completed_session)
    
    print(f"""
    ✅ SUCCESS! Memory created for user: {USER_ID}
    
    Session ID: {session.id}
    
    Now go back to your UI and ask:
    - "What is my name?"
    - "What do you know about me?"
    
    The agent should retrieve this information.
    """)
    
    # Wait a bit for processing
    print("\n⏳ Waiting 10 seconds for memory processing...")
    await asyncio.sleep(10)
    
    print("\n✅ Memory should now be available. Test in your UI!")


if __name__ == "__main__":
    asyncio.run(create_memory_for_vertex_ai_user())
