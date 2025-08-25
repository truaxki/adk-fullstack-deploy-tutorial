#!/usr/bin/env python3
"""
Test progression from simple to complex agent configurations
"""

import asyncio
import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

from google.adk.runners import Runner
from google.adk.sessions import VertexAiSessionService
from google.adk.memory import VertexAiMemoryBankService
from google.genai.types import Content, Part

PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')


async def test_agent_configuration(agent, description: str):
    """Test a specific agent configuration"""
    
    user_id = "ab84d1a0-c3f5-450b-aae3-acd79c520308"
    
    print(f"\n{'='*60}")
    print(f"Testing: {description}")
    print('='*60)
    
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
    
    # Test query
    message = Content(
        parts=[Part(text="What is my name?")],
        role="user"
    )
    
    response = ""
    error = None
    
    try:
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session.id,
            new_message=message
        ):
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text'):
                        response += part.text
    except Exception as e:
        error = str(e)
    
    if error:
        print(f"❌ ERROR: {error[:100]}")
        return False
    elif response:
        print(f"✅ Response: {response[:200]}")
        return True
    else:
        print("⚠️ EMPTY RESPONSE")
        return False


async def main():
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║   PROGRESSIVE AGENT TESTING                               ║
    ╚════════════════════════════════════════════════════════════╝
    
    Testing from simple to complex to find where it breaks.
    """)
    
    # Test 1: Import and test the simple agent
    print("\n1️⃣ Testing simplified agent...")
    from app.agent_simple import root_agent as simple_agent
    result1 = await test_agent_configuration(simple_agent, "Simple Agent")
    
    # Test 2: Try to test the current complex agent (if it doesn't error on import)
    print("\n2️⃣ Testing current complex agent...")
    try:
        from app.agent import root_agent as complex_agent
        result2 = await test_agent_configuration(complex_agent, "Complex Agent")
    except Exception as e:
        print(f"❌ Cannot test complex agent: {e}")
        result2 = False
    
    print(f"""
    
    ═══════════════════════════════════════════════════════════════
    RESULTS
    ═══════════════════════════════════════════════════════════════
    
    Simple Agent: {'✅ WORKS' if result1 else '❌ FAILS'}
    Complex Agent: {'✅ WORKS' if result2 else '❌ FAILS'}
    
    RECOMMENDATION:
    {'Use the simple agent configuration' if result1 and not result2 else
     'Both work - issue is elsewhere' if result1 and result2 else
     'Both fail - deeper issue with deployment'}
    ═══════════════════════════════════════════════════════════════
    """)


if __name__ == "__main__":
    asyncio.run(main())
