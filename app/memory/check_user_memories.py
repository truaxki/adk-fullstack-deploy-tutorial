#!/usr/bin/env python3
"""
Check what memories exist for a user
Simple script to verify if memories are accessible
"""

import asyncio
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

from google.adk.sessions import VertexAiSessionService
from google.adk.memory import VertexAiMemoryBankService
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.tools import load_memory
from google.genai.types import Content, Part

# Configuration
PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')
MODEL = os.getenv('MODEL', 'gemini-2.0-flash')


async def check_user_memories(user_id: str):
    """
    Check what memories exist for a user
    """
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   CHECKING MEMORIES FOR USER                              ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    print(f"👤 User ID: {user_id}")
    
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
    
    # Create agent with memory tool
    agent = LlmAgent(
        model=MODEL,
        name="MemoryChecker",
        instruction="Search your memory for what you know about the user. List everything you remember.",
        tools=[load_memory]
    )
    
    # Create runner
    runner = Runner(
        agent=agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    # Create a session for searching
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    
    print(f"🔍 Searching memories...\n")
    
    # Ask what the agent knows
    query = Content(
        parts=[Part(text="What do you know about me? Search your memory and list everything.")],
        role="user"
    )
    
    response = ""
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=query
    ):
        if event.is_final_response() and event.content and event.content.parts:
            response = event.content.parts[0].text
    
    print("="*60)
    print("🧠 MEMORY SEARCH RESULTS:")
    print("="*60)
    print(response)
    print("="*60)
    
    return response


async def main():
    """
    Check memories for different users
    """
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║          MEMORY CHECKER - See What Agent Remembers        ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Test with known user that has memories
    test_users = [
        "test-user-memory-demo",  # User from your previous test
        "test-ui-user-001",  # User we might create memories for
        # Add your actual Supabase user ID here
    ]
    
    print("\nWhich user do you want to check?")
    for i, user in enumerate(test_users, 1):
        print(f"{i}. {user}")
    print("0. Enter custom user ID")
    
    choice = input("\nChoice: ")
    
    if choice == "0":
        user_id = input("Enter user ID: ")
    else:
        try:
            user_id = test_users[int(choice) - 1]
        except:
            print("Invalid choice")
            return
    
    await check_user_memories(user_id)


if __name__ == "__main__":
    asyncio.run(main())
