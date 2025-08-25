#!/usr/bin/env python3
"""
Simple script to create memory for vertex-ai user
This should make memories retrievable in the UI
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
from google.adk.tools import load_memory

# Configuration
PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')


async def main():
    """
    Create memory for vertex-ai user and then test retrieval
    """
    
    USER_ID = "vertex-ai"
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   CREATING & TESTING MEMORY FOR: {USER_ID}              ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize services
    print("🔧 Initializing services...")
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
    print("✅ Services ready")
    
    # STEP 1: Create a memory
    print("\n📝 STEP 1: Creating memory session...")
    
    agent = LlmAgent(
        model="gemini-2.0-flash",
        name="MemoryCreator",
        instruction="Help create memories for the user."
    )
    
    runner = Runner(
        agent=agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    # Create session
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=USER_ID
    )
    print(f"✅ Session created: {session.id}")
    
    # Add information
    print("💬 Adding user information...")
    
    messages = [
        "My name is Kirk Truax.",
        "I live in Austin, Texas.",
        "I'm building an AI agent system called AgentLocker.",
        "I use Google ADK, Vertex AI, and Supabase.",
        "My favorite programming language is Python."
    ]
    
    for msg in messages:
        user_msg = Content(
            parts=[Part(text=msg)],
            role="user"
        )
        
        print(f"   Adding: {msg}")
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=session.id,
            new_message=user_msg
        ):
            if event.is_final_response():
                pass  # Message processed
    
    print("✅ All information added")
    
    # Add to memory bank
    print("\n🧠 Adding session to Memory Bank...")
    completed_session = await session_service.get_session(
        app_name="astra",
        user_id=USER_ID,
        session_id=session.id
    )
    
    await memory_service.add_session_to_memory(completed_session)
    print("✅ Session saved to memory!")
    
    # Wait for processing
    print("\n⏳ Waiting 15 seconds for memory processing...")
    await asyncio.sleep(15)
    
    # STEP 2: Test retrieval
    print("\n🔍 STEP 2: Testing memory retrieval...")
    
    # Create new agent with memory tool
    test_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="MemoryTester",
        instruction="Search your memory to answer questions. Always use the load_memory tool first.",
        tools=[load_memory]
    )
    
    test_runner = Runner(
        agent=test_agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    # Create new session for testing
    test_session = await test_runner.session_service.create_session(
        app_name="astra",
        user_id=USER_ID
    )
    
    # Test queries
    test_queries = [
        "What is my name?",
        "Where do I live?",
        "What am I building?"
    ]
    
    for query in test_queries:
        print(f"\n❓ Asking: {query}")
        print("-" * 40)
        
        msg = Content(
            parts=[Part(text=query)],
            role="user"
        )
        
        response = ""
        async for event in test_runner.run_async(
            user_id=USER_ID,
            session_id=test_session.id,
            new_message=msg
        ):
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text'):
                        response = part.text
        
        print(f"💬 Response: {response[:200]}")
    
    print(f"""
    
    ═══════════════════════════════════════════════════════════════
    ✅ MEMORY CREATED AND TESTED!
    ═══════════════════════════════════════════════════════════════
    
    User ID: {USER_ID}
    Memory Session: {session.id}
    
    Now go to your UI and test:
    1. Make sure you're logged in as "vertex-ai"
    2. Ask: "What is my name?"
    3. The agent should respond: "Kirk Truax"
    
    If it still doesn't work, the issue might be:
    - The user ID in the UI doesn't match "vertex-ai"
    - There's a delay in memory processing
    - The backend is using a different user ID
    
    Check your browser console for the actual user ID being sent.
    ═══════════════════════════════════════════════════════════════
    """)


if __name__ == "__main__":
    asyncio.run(main())
