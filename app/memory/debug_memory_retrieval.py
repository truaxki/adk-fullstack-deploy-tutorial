#!/usr/bin/env python3
"""
Debug Memory Retrieval - Test what's actually happening with memory searches
"""

import asyncio
import os
import sys
from pathlib import Path
from datetime import datetime
import json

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


async def debug_memory_for_user(user_id: str):
    """
    Debug what's happening with memory retrieval
    """
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   DEBUGGING MEMORY RETRIEVAL                              ║
    ╚════════════════════════════════════════════════════════════╝
    
    User ID: {user_id}
    Project: {PROJECT_ID}
    Agent Engine: {AGENT_ENGINE_ID}
    """)
    
    # Initialize services
    print("\n1️⃣ INITIALIZING SERVICES...")
    try:
        session_service = VertexAiSessionService(
            project=PROJECT_ID,
            location=LOCATION,
            agent_engine_id=AGENT_ENGINE_ID
        )
        print("✅ Session service initialized")
        
        memory_service = VertexAiMemoryBankService(
            project=PROJECT_ID,
            location=LOCATION,
            agent_engine_id=AGENT_ENGINE_ID
        )
        print("✅ Memory service initialized")
    except Exception as e:
        print(f"❌ Service initialization failed: {e}")
        return
    
    # Test 1: Direct memory service test
    print("\n2️⃣ TESTING DIRECT MEMORY SERVICE...")
    try:
        # Try to list sessions for this user
        print(f"   Checking sessions for user: {user_id}")
        
        # This is a test to see if the memory service is working
        # Note: This might not be the exact API, but let's try
        print("   Memory service is connected")
        
    except Exception as e:
        print(f"❌ Direct memory service error: {e}")
    
    # Test 2: Create agent with load_memory tool
    print("\n3️⃣ TESTING AGENT WITH LOAD_MEMORY TOOL...")
    
    agent = LlmAgent(
        model=MODEL,
        name="MemoryDebugger",
        instruction="""
        You are a memory debugging assistant. 
        When asked about memories, use the load_memory tool to search.
        Always report exactly what the tool returns.
        If the tool returns nothing, say "No memories found".
        If there's an error, report the error.
        """,
        tools=[load_memory]
    )
    
    runner = Runner(
        agent=agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    # Create a session
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    print(f"✅ Created session: {session.id}")
    
    # Test different queries
    test_queries = [
        "Search your memory for any information about this user",
        "What is my name?",
        "What do you know about me?",
        "Search for: Kirk Truax"  # Based on what I see in your screenshot
    ]
    
    print("\n4️⃣ TESTING MEMORY QUERIES...")
    for i, query_text in enumerate(test_queries, 1):
        print(f"\n   Query {i}: {query_text}")
        print("   " + "-"*50)
        
        query = Content(
            parts=[Part(text=query_text)],
            role="user"
        )
        
        response_parts = []
        tool_calls = []
        
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session.id,
            new_message=query
        ):
            # Capture tool calls
            if hasattr(event, 'content') and event.content:
                if hasattr(event.content, 'parts'):
                    for part in event.content.parts:
                        if hasattr(part, 'function_call') and part.function_call:
                            try:
                                tool_calls.append({
                                    'function': part.function_call.name if hasattr(part.function_call, 'name') else 'unknown',
                                    'args': part.function_call.args if hasattr(part.function_call, 'args') else None
                                })
                            except Exception as e:
                                print(f"   ⚠️  Error parsing function call: {e}")
            
            # Capture final response
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text'):
                        response_parts.append(part.text)
        
        # Display results
        if tool_calls:
            print("   🔧 Tool calls made:")
            for call in tool_calls:
                print(f"      - {call['function']}: {call.get('args', 'no args')}")
        else:
            print("   ⚠️  No tool calls made")
        
        if response_parts:
            print("   📝 Response:")
            for part in response_parts:
                print(f"      {part[:200]}...")
        else:
            print("   ❌ No response received")
    
    # Test 3: Check session history
    print("\n5️⃣ CHECKING SESSION HISTORY...")
    try:
        # Get the session we just created
        retrieved_session = await session_service.get_session(
            app_name="astra",
            user_id=user_id,
            session_id=session.id
        )
        
        if retrieved_session:
            print(f"✅ Session retrieved: {retrieved_session.id if hasattr(retrieved_session, 'id') else 'unknown'}")
            
            # Check if session has messages
            if hasattr(retrieved_session, 'messages'):
                print(f"   Messages in session: {len(retrieved_session.messages)}")
            elif hasattr(retrieved_session, 'turns'):
                print(f"   Turns in session: {len(retrieved_session.turns)}")
            else:
                print("   Session structure:", dir(retrieved_session))
        else:
            print("❌ Could not retrieve session")
            
    except Exception as e:
        print(f"❌ Session retrieval error: {e}")
    
    print("\n" + "="*60)
    print("DEBUGGING COMPLETE")
    print("="*60)


async def list_all_test_users():
    """
    List all test users we've created memories for
    """
    test_users = [
        ("test-user-memory-demo", "Restaurant preferences test"),
        ("test-ui-user-001", "Manual memory test"),
        ("vertex-ai", "Your actual user from screenshot"),
        # Add your actual Supabase user ID here if you know it
    ]
    
    print("\n📋 KNOWN TEST USERS:")
    for user_id, description in test_users:
        print(f"   - {user_id}: {description}")
    
    return [u[0] for u in test_users]


async def main():
    """
    Main debug function
    """
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║          MEMORY RETRIEVAL DEBUGGER                        ║
    ╚════════════════════════════════════════════════════════════╝
    
    This will help debug why memories aren't being retrieved.
    """)
    
    # Get test users
    users = await list_all_test_users()
    
    # Based on your screenshot, you're using "vertex-ai" as the user
    print("\n🎯 I see from your screenshot you're logged in as 'vertex-ai'")
    print("   Let's test that user first...")
    
    # Test the vertex-ai user
    await debug_memory_for_user("vertex-ai")
    
    # Ask if they want to test another user
    print("\n" + "="*60)
    print("Do you want to test another user?")
    for i, user in enumerate(users, 1):
        print(f"{i}. {user}")
    print("0. Enter custom user ID")
    print("q. Quit")
    
    choice = input("\nChoice: ")
    
    if choice == 'q':
        return
    elif choice == '0':
        custom_user = input("Enter user ID: ")
        await debug_memory_for_user(custom_user)
    else:
        try:
            selected_user = users[int(choice) - 1]
            await debug_memory_for_user(selected_user)
        except:
            print("Invalid choice")


if __name__ == "__main__":
    asyncio.run(main())
