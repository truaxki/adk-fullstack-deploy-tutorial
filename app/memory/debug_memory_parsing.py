#!/usr/bin/env python3
"""
Deep debug of the load_memory tool to see what's actually being returned
"""

import asyncio
import os
import sys
from pathlib import Path
import json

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


async def debug_memory_tool(user_id: str):
    """
    Debug what the load_memory tool actually returns
    """
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   DEEP DEBUG: LOAD_MEMORY TOOL                            ║
    ╚════════════════════════════════════════════════════════════╝
    
    User ID: {user_id}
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
    
    # Create a debug agent that will show us everything
    debug_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="MemoryDebugger",
        instruction="""
        You are a memory debugging assistant.
        When you use the load_memory tool, report EXACTLY what it returns.
        Include:
        1. The raw response structure
        2. Any error messages
        3. The number of results
        4. The actual content if any
        
        Be very detailed about what the tool returns.
        """,
        tools=[load_memory]
    )
    
    runner = Runner(
        agent=debug_agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    # Create session
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    
    print(f"✅ Debug session created: {session.id}")
    
    # Test different query patterns
    test_queries = [
        "Use the load_memory tool to search for any memories about this user and tell me exactly what the tool returns",
        "Search memory for 'Kirk Truax' and report the raw response",
        "Use load_memory to find information about 'AgentLocker' and show me the exact response structure",
    ]
    
    for i, query_text in enumerate(test_queries, 1):
        print(f"\n{'='*60}")
        print(f"Query {i}: {query_text[:80]}...")
        print('='*60)
        
        message = Content(
            parts=[Part(text=query_text)],
            role="user"
        )
        
        # Capture all events to see what's happening
        all_events = []
        function_calls = []
        final_response = ""
        
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session.id,
            new_message=message
        ):
            # Store all events for debugging
            if hasattr(event, '__dict__'):
                all_events.append(str(event.__dict__)[:200])
            
            # Check for function calls
            if hasattr(event, 'content') and event.content:
                if hasattr(event.content, 'parts'):
                    for part in event.content.parts:
                        # Check if this is a function call
                        if hasattr(part, 'function_call') and part.function_call:
                            try:
                                fc_info = {
                                    'has_name': hasattr(part.function_call, 'name'),
                                    'has_args': hasattr(part.function_call, 'args'),
                                    'has_id': hasattr(part.function_call, 'id'),
                                }
                                
                                if hasattr(part.function_call, 'name'):
                                    fc_info['name'] = part.function_call.name
                                if hasattr(part.function_call, 'args'):
                                    fc_info['args'] = str(part.function_call.args)[:100]
                                    
                                function_calls.append(fc_info)
                                print(f"\n🔧 Function call detected: {fc_info}")
                            except Exception as e:
                                print(f"⚠️ Error parsing function call: {e}")
                        
                        # Check for function response
                        if hasattr(part, 'function_response'):
                            print(f"\n📦 Function response detected")
                            if hasattr(part.function_response, 'response'):
                                print(f"   Response: {str(part.function_response.response)[:200]}")
                            if hasattr(part.function_response, 'name'):
                                print(f"   Name: {part.function_response.name}")
                            if hasattr(part.function_response, 'id'):
                                print(f"   ID: {part.function_response.id}")
            
            # Get final response
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text'):
                        final_response += part.text
        
        # Display results
        print(f"\n📊 Results:")
        print(f"   Events captured: {len(all_events)}")
        print(f"   Function calls: {len(function_calls)}")
        
        if function_calls:
            print(f"\n🔧 Function calls made:")
            for fc in function_calls:
                print(f"   - {fc}")
        
        if final_response:
            print(f"\n💬 Agent's final response:")
            print("-" * 40)
            print(final_response[:500])
            if len(final_response) > 500:
                print("... (truncated)")
    
    print("\n" + "="*60)
    print("DEBUG COMPLETE")
    print("="*60)


async def test_direct_memory_api(user_id: str):
    """
    Try to access memory more directly to see what's stored
    """
    
    print(f"""
    
    ╔════════════════════════════════════════════════════════════╗
    ║   TESTING DIRECT MEMORY ACCESS                            ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    try:
        import vertexai
        from google.cloud import aiplatform
        
        vertexai.init(project=PROJECT_ID, location=LOCATION)
        
        # Try to access the reasoning engine directly
        print(f"🔍 Attempting direct access to Agent Engine...")
        print(f"   Project: {PROJECT_ID}")
        print(f"   Location: {LOCATION}")
        print(f"   Agent Engine ID: {AGENT_ENGINE_ID}")
        print(f"   User ID: {user_id}")
        
        # This might not work but let's try
        client = aiplatform.gapic.ReasoningEngineServiceClient(
            client_options={"api_endpoint": f"{LOCATION}-aiplatform.googleapis.com"}
        )
        
        parent = f"projects/{PROJECT_ID}/locations/{LOCATION}/reasoningEngines/{AGENT_ENGINE_ID}"
        print(f"   Parent: {parent}")
        
        # Note: This is experimental - the actual API might be different
        print("\n⚠️ Direct API access may not be available")
        print("   The Memory Bank is managed through ADK abstractions")
        
    except Exception as e:
        print(f"❌ Direct access error (expected): {e}")
    
    print("\n💡 The issue is likely in how the load_memory tool returns data")
    print("   or how the agent processes the response.")


async def main():
    """
    Main debug function
    """
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║   MEMORY TOOL PARSING DEBUGGER                            ║
    ╚════════════════════════════════════════════════════════════╝
    
    This will help us understand what the load_memory tool
    actually returns and why it might not be working.
    """)
    
    # Test with the Supabase user that has memories
    test_users = [
        ("ab84d1a0-c3f5-450b-aae3-acd79c520308", "Supabase user from screenshot"),
        ("test-user-memory-demo", "Test user with restaurant preferences"),
    ]
    
    print("\n📋 Which user to debug?")
    for i, (uid, desc) in enumerate(test_users, 1):
        print(f"{i}. {uid[:20]}... - {desc}")
    print("0. Enter custom user ID")
    
    choice = input("\nChoice (default=1): ").strip() or "1"
    
    if choice == "0":
        user_id = input("Enter user ID: ").strip()
    else:
        try:
            user_id = test_users[int(choice) - 1][0]
        except:
            user_id = test_users[0][0]
    
    print(f"\n🎯 Testing with user: {user_id}")
    
    # Run debug
    await debug_memory_tool(user_id)
    
    # Try direct access
    await test_direct_memory_api(user_id)
    
    print("""
    
    ═══════════════════════════════════════════════════════════════
    DEBUGGING SUMMARY
    ═══════════════════════════════════════════════════════════════
    
    If the load_memory tool is being called but returning empty:
    
    1. The tool might be working but returning an empty result set
    2. The memory generation might be delayed (try waiting longer)
    3. The query might not match the stored memories
    4. There might be a permission or scope issue
    
    Check the agent's response above to see what it reports
    about the tool's actual return value.
    ═══════════════════════════════════════════════════════════════
    """)


if __name__ == "__main__":
    asyncio.run(main())
