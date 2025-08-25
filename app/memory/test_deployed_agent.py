#!/usr/bin/env python3
"""
Test if the issue is with the deployed agent vs local agents
"""

import asyncio
import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# Import your deployed agent
from app.agent import root_agent
from google.adk.runners import Runner
from google.adk.sessions import VertexAiSessionService
from google.adk.memory import VertexAiMemoryBankService
from google.genai.types import Content, Part

PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')


async def test_deployed_agent_locally():
    """
    Test the actual deployed agent configuration locally
    """
    
    user_id = "ab84d1a0-c3f5-450b-aae3-acd79c520308"
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   TESTING YOUR DEPLOYED AGENT LOCALLY                     ║
    ╚════════════════════════════════════════════════════════════╝
    
    This uses the EXACT agent configuration that's deployed.
    If this works locally but not in UI, it's a frontend issue.
    If this also returns empty, it's an agent configuration issue.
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
    
    # Use YOUR actual deployed agent
    print("\n🤖 Using your deployed agent configuration...")
    print(f"   Agent name: {root_agent.name}")
    print(f"   Model: {root_agent.model}")
    print(f"   Has memory tool: {bool(root_agent.tools)}")
    
    runner = Runner(
        agent=root_agent,  # Your actual agent
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    # Create session
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    
    print(f"\n✅ Session created: {session.id}")
    
    # Test queries
    test_queries = [
        "What is my name?",
        "What do you know about me?",
        "Search your memory and tell me about myself"
    ]
    
    for i, query_text in enumerate(test_queries, 1):
        print(f"\n{'='*60}")
        print(f"TEST {i}: {query_text}")
        print('='*60)
        
        message = Content(
            parts=[Part(text=query_text)],
            role="user"
        )
        
        response = ""
        error = None
        events_count = 0
        
        try:
            print("⏳ Waiting for response...")
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session.id,
                new_message=message
            ):
                events_count += 1
                
                # Log any function calls
                if hasattr(event, 'content') and event.content:
                    if hasattr(event.content, 'parts'):
                        for part in event.content.parts:
                            if hasattr(part, 'function_call') and part.function_call:
                                print(f"   🔧 Memory tool called")
                
                # Get final response
                if event.is_final_response() and event.content and event.content.parts:
                    for part in event.content.parts:
                        if hasattr(part, 'text'):
                            response += part.text
            
        except Exception as e:
            error = str(e)
        
        print(f"\n📊 Results:")
        print(f"   Events received: {events_count}")
        
        if error:
            print(f"   ❌ ERROR: {error}")
        elif response:
            print(f"   ✅ Response received ({len(response)} chars)")
            print(f"   Response: {response[:500]}")
        else:
            print(f"   ⚠️ EMPTY RESPONSE!")
            print(f"   This is the issue - agent returns nothing")
    
    print(f"""
    
    ═══════════════════════════════════════════════════════════════
    DIAGNOSIS
    ═══════════════════════════════════════════════════════════════
    
    If responses are empty here:
    - The agent configuration has an issue
    - The instruction might be causing the agent to fail
    - Try simplifying the agent instructions
    
    If responses work here but not in UI:
    - Frontend is dropping the response
    - Backend API might have a timeout
    - Streaming might be broken
    
    We know memories exist for user: {user_id}
    - Kirk Truax
    - Austin, Texas
    - AgentLocker Research Platform
    ═══════════════════════════════════════════════════════════════
    """)


if __name__ == "__main__":
    asyncio.run(test_deployed_agent_locally())
