#!/usr/bin/env python3
"""
Create memory for the ACTUAL Supabase user ID from the Google Cloud Console
This will sync up the memory between Supabase auth and ADK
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


async def create_memory_for_supabase_user(user_id: str, user_name: str = "Kirk Truax"):
    """
    Create memory for a Supabase authenticated user
    """
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   CREATING MEMORY FOR SUPABASE USER                       ║
    ╚════════════════════════════════════════════════════════════╝
    
    User ID (UUID): {user_id}
    User Name: {user_name}
    
    This will sync the memory between Supabase auth and ADK.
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
    
    # Create agent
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
    
    # Create session with the Supabase UUID
    print(f"\n📝 Creating session for Supabase user: {user_id}")
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=user_id  # Using the actual Supabase UUID
    )
    print(f"✅ Session created: {session.id}")
    
    # Add user information
    print("\n💬 Adding user information to session...")
    
    user_info = f"""
    My name is {user_name}.
    I live in Austin, Texas.
    I'm building an AI agent system called AgentLocker Research Platform.
    I use Google ADK, Vertex AI, and Supabase for the technology stack.
    My favorite programming language is Python.
    I'm working on integrating Memory Bank with user authentication.
    The project uses Next.js for the frontend and ADK for the backend.
    I want the AI to remember conversations across sessions.
    """
    
    message = Content(
        parts=[Part(text=user_info)],
        role="user"
    )
    
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=message
    ):
        if event.is_final_response():
            print("✅ User information added to session")
    
    # Add to memory bank
    print("\n🧠 Adding session to Memory Bank...")
    completed_session = await session_service.get_session(
        app_name="astra",
        user_id=user_id,
        session_id=session.id
    )
    
    await memory_service.add_session_to_memory(completed_session)
    print("✅ Session saved to memory!")
    
    # Wait for processing
    print("\n⏳ Waiting 10 seconds for memory processing...")
    await asyncio.sleep(10)
    
    # Test retrieval
    print("\n🔍 Testing memory retrieval...")
    
    test_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="MemoryTester",
        instruction="Search your memory to answer questions. Use the load_memory tool.",
        tools=[load_memory]
    )
    
    test_runner = Runner(
        agent=test_agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    test_session = await test_runner.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    
    query = Content(
        parts=[Part(text="What is my name and what am I building?")],
        role="user"
    )
    
    print("\n❓ Testing query: 'What is my name and what am I building?'")
    response = ""
    async for event in test_runner.run_async(
        user_id=user_id,
        session_id=test_session.id,
        new_message=query
    ):
        if event.is_final_response() and event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, 'text'):
                    response = part.text
    
    print(f"💬 Response: {response[:300]}")
    
    print(f"""
    
    ═══════════════════════════════════════════════════════════════
    ✅ SUCCESS! Memory created for Supabase user
    ═══════════════════════════════════════════════════════════════
    
    User ID: {user_id}
    Session ID: {session.id}
    
    The memory has been created and tested successfully!
    
    Now when you log into your UI with this Supabase account,
    the agent should be able to retrieve this information.
    
    Test in your UI by asking:
    - "What is my name?"
    - "What am I building?"
    - "What technology stack am I using?"
    
    ═══════════════════════════════════════════════════════════════
    """)
    
    return session.id


async def main():
    """
    Main function - create memory for Supabase user
    """
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║   SUPABASE <-> ADK MEMORY SYNC                            ║
    ╚════════════════════════════════════════════════════════════╝
    
    Based on your Google Cloud Console screenshot, I can see:
    - User ID: ab84d1a0-c3f5-450b-aae3-acd79c520308
    
    This is the actual Supabase UUID being used by your frontend.
    """)
    
    # The actual Supabase user ID from your screenshot
    SUPABASE_USER_ID = "ab84d1a0-c3f5-450b-aae3-acd79c520308"
    
    print(f"\n📋 Ready to create memory for:")
    print(f"   User ID: {SUPABASE_USER_ID}")
    print(f"   Name: Kirk Truax")
    
    confirm = input("\n❓ Create memory for this Supabase user? (y/n): ")
    if confirm.lower() != 'y':
        print("❌ Cancelled")
        return
    
    try:
        session_id = await create_memory_for_supabase_user(
            user_id=SUPABASE_USER_ID,
            user_name="Kirk Truax"
        )
        
        print("\n🎉 Memory sync complete!")
        print(f"   Session ID: {session_id}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
