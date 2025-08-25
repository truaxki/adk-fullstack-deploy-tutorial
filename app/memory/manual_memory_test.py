#!/usr/bin/env python3
"""
Manual Memory Test - Simple proof of concept
Create a memory for a specific user that can be retrieved through the UI
"""

import asyncio
import os
import sys
from pathlib import Path
from datetime import datetime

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
from google.genai.types import Content, Part

# Configuration
PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')
MODEL = os.getenv('MODEL', 'gemini-2.0-flash')


async def create_memory_for_user(user_id: str, user_info: dict):
    """
    Create a simple memory for a specific user
    This will be retrievable when the user chats through the UI
    """
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   CREATING MEMORY FOR USER: {user_id[:20]}...           ║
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
    
    # Create a simple agent
    agent = LlmAgent(
        model=MODEL,
        name="MemoryCreator",
        instruction="You are helping to create memories for the user."
    )
    
    # Create runner
    runner = Runner(
        agent=agent,
        app_name="astra",  # Your app name
        session_service=session_service,
        memory_service=memory_service
    )
    
    # Create a session for this user
    print(f"📝 Creating session for user: {user_id}")
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    print(f"✅ Session created: {session.id}")
    
    # Add user information as conversation
    print("\n💬 Adding user information to session...")
    
    # Create conversation based on user info
    messages = []
    for key, value in user_info.items():
        messages.append(f"My {key} is {value}.")
    
    # Add all info as one conversation
    user_message = Content(
        parts=[Part(text=" ".join(messages))],
        role="user"
    )
    
    # Get agent response
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=user_message
    ):
        if event.is_final_response():
            print("✅ Conversation added to session")
    
    # Add session to memory bank
    print("\n🧠 Adding session to Memory Bank...")
    completed_session = await session_service.get_session(
        app_name="astra",
        user_id=user_id,
        session_id=session.id
    )
    
    await memory_service.add_session_to_memory(completed_session)
    print("✅ Session added to memory!")
    
    print(f"""
    ═══════════════════════════════════════════════════════════════
    ✅ MEMORY CREATED SUCCESSFULLY!
    ═══════════════════════════════════════════════════════════════
    User ID: {user_id}
    Session ID: {session.id}
    Memory contains: {', '.join(user_info.keys())}
    
    📱 TEST IN UI:
    1. Log in with this user ID
    2. Ask the agent: "What do you know about me?"
    3. The agent should retrieve this information from memory
    ═══════════════════════════════════════════════════════════════
    """)
    
    return session.id


async def main():
    """
    Main function - Set up memory for a specific user
    """
    
    # ============================================================
    # CONFIGURE YOUR TEST USER HERE
    # ============================================================
    
    # Option 1: Use a Supabase user ID (from auth.users table)
    # Replace this with an actual user ID from your Supabase auth
    USER_ID = "ab84d1a0-c3f5-450b-aae3-acd79c520308"  # CHANGE THIS to your actual user ID
    
    # Option 2: If you know a specific user's email/ID from Supabase
    # USER_ID = "your-actual-supabase-user-id-here"
    
    # Information to remember about this user
    USER_INFO = {
        "name": "Kirk Truax",
        "location": "Charleston, SC",
        "occupation": "Data Scientist",
        "favorite programming language": "Python",
        "current project": "Building an AI agent system with Google ADK",
        "preferred working hours": "9 AM to 5 PM",
        "team size": "1 developer",
        "company": "AgentLocker"
    }
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║          MANUAL MEMORY CREATION FOR UI TESTING            ║
    ╚════════════════════════════════════════════════════════════╝
    
    This script will create memories for a user that can be
    retrieved when they chat through your UI.
    """)
    
    print(f"\n📋 Configuration:")
    print(f"   User ID: {USER_ID}")
    print(f"   Information to save: {len(USER_INFO)} items")
    
    confirm = input("\n❓ Create memory for this user? (y/n): ")
    if confirm.lower() != 'y':
        print("❌ Cancelled")
        return
    
    try:
        session_id = await create_memory_for_user(USER_ID, USER_INFO)
        
        print("\n" + "="*60)
        print("🎉 SUCCESS! Memory has been created.")
        print("="*60)
        print("\n📝 NEXT STEPS:")
        print("1. Go to your UI and log in")
        print("2. Start a new chat")
        print("3. Ask: 'What do you know about me?'")
        print("4. The agent should retrieve the saved information")
        print("\n💡 If the agent doesn't find the memory:")
        print("   - Make sure the user ID matches exactly")
        print("   - Wait 30-60 seconds for memory processing")
        print("   - Check that the agent has the load_memory tool")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
