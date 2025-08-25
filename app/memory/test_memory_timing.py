#!/usr/bin/env python3
"""
Test if memories need explicit generation or if there's a delay
"""

import asyncio
import os
import sys
from pathlib import Path
from datetime import datetime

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


async def test_memory_lifecycle(user_id: str):
    """
    Test the complete memory lifecycle with timing
    """
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   TESTING MEMORY LIFECYCLE & TIMING                       ║
    ╚════════════════════════════════════════════════════════════╝
    
    User ID: {user_id}
    Timestamp: {datetime.now().isoformat()}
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
    
    # STEP 1: Create a new session with unique content
    print("\n📝 STEP 1: Creating new session with unique content...")
    
    agent = LlmAgent(
        model="gemini-2.0-flash",
        name="MemoryCreator",
        instruction="Help create test memories."
    )
    
    runner = Runner(
        agent=agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    
    print(f"✅ Session created: {session.id}")
    
    # Add unique content with timestamp
    unique_content = f"""
    TEST MEMORY CREATED AT: {datetime.now().isoformat()}
    My test code is: TEST-{datetime.now().strftime('%H%M%S')}
    My favorite color is: BLUE-{datetime.now().strftime('%H%M%S')}
    This is a unique test session for debugging memory retrieval.
    """
    
    message = Content(
        parts=[Part(text=unique_content)],
        role="user"
    )
    
    print(f"💬 Adding unique content: {unique_content[:100]}...")
    
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=message
    ):
        if event.is_final_response():
            print("✅ Content added to session")
    
    # STEP 2: Add session to memory
    print("\n🧠 STEP 2: Adding session to memory bank...")
    
    completed_session = await session_service.get_session(
        app_name="astra",
        user_id=user_id,
        session_id=session.id
    )
    
    await memory_service.add_session_to_memory(completed_session)
    print(f"✅ Session added to memory at: {datetime.now().isoformat()}")
    
    # STEP 3: Test retrieval at different intervals
    print("\n🔍 STEP 3: Testing retrieval at different time intervals...")
    
    test_intervals = [0, 5, 10, 20, 30]  # seconds
    
    for wait_time in test_intervals:
        if wait_time > 0:
            print(f"\n⏳ Waiting {wait_time} seconds...")
            await asyncio.sleep(wait_time)
        
        print(f"\n🔍 Testing retrieval after {wait_time} seconds...")
        
        # Create test agent with memory tool
        test_agent = LlmAgent(
            model="gemini-2.0-flash",
            name="MemoryTester",
            instruction="""
            Search your memory for the test code and favorite color.
            Use the load_memory tool and report what you find.
            If you find nothing, say "No memories found".
            """,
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
            parts=[Part(text="What is my test code and favorite color?")],
            role="user"
        )
        
        response = ""
        tool_called = False
        
        async for event in test_runner.run_async(
            user_id=user_id,
            session_id=test_session.id,
            new_message=query
        ):
            # Check if tool was called
            if hasattr(event, 'content') and event.content:
                if hasattr(event.content, 'parts'):
                    for part in event.content.parts:
                        if hasattr(part, 'function_call') and part.function_call:
                            tool_called = True
            
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text'):
                        response = part.text
        
        print(f"   Tool called: {'✅ Yes' if tool_called else '❌ No'}")
        print(f"   Response: {response[:200]}")
        
        # Check if the unique content was found
        if "TEST-" in response or "BLUE-" in response:
            print(f"   ✅ MEMORY RETRIEVED SUCCESSFULLY after {wait_time} seconds!")
            print(f"   Found unique content in response")
            break
        else:
            print(f"   ❌ Memory not found in response after {wait_time} seconds")
    
    print(f"""
    
    ═══════════════════════════════════════════════════════════════
    LIFECYCLE TEST COMPLETE
    ═══════════════════════════════════════════════════════════════
    
    Session ID: {session.id}
    User ID: {user_id}
    
    If memories were not retrieved:
    1. Memory generation might be asynchronous and take longer
    2. The load_memory tool might not be configured correctly
    3. There might be a scope or permission issue
    
    If memories WERE retrieved:
    - Note the time it took for them to become available
    - This delay should be considered in production
    ═══════════════════════════════════════════════════════════════
    """)


async def main():
    """
    Main function
    """
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║   MEMORY RETRIEVAL TIMING & PARSING TEST                  ║
    ╚════════════════════════════════════════════════════════════╝
    
    This will create a new memory with unique content and test
    retrieval at different time intervals.
    """)
    
    # Use the Supabase user ID
    user_id = "ab84d1a0-c3f5-450b-aae3-acd79c520308"
    
    print(f"\n🎯 Testing with user: {user_id}")
    confirm = input("Continue? (y/n): ")
    
    if confirm.lower() == 'y':
        await test_memory_lifecycle(user_id)
    
    print("\n💡 Also run debug_memory_parsing.py for detailed tool output")


if __name__ == "__main__":
    asyncio.run(main())
