#!/usr/bin/env python3
"""
Test what happens when the agent tries to use memory tool responses
Focus on the empty response issue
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

PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')


async def test_memory_response_handling(user_id: str):
    """
    Test if the agent can handle memory responses without failing
    """
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   TESTING MEMORY RESPONSE HANDLING                        ║
    ╚════════════════════════════════════════════════════════════╝
    
    User ID: {user_id}
    
    Testing if agent fails when processing memory responses...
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
    
    # Test 1: Simple agent without complex instructions
    print("\n1️⃣ TEST 1: Simple agent with basic instructions")
    print("-" * 50)
    
    simple_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="SimpleMemoryAgent",
        instruction="When asked about the user, use the load_memory tool and simply repeat what you find.",
        tools=[load_memory]
    )
    
    runner1 = Runner(
        agent=simple_agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    session1 = await runner1.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    
    query1 = Content(
        parts=[Part(text="What is my name?")],
        role="user"
    )
    
    response1 = ""
    error1 = None
    
    try:
        async for event in runner1.run_async(
            user_id=user_id,
            session_id=session1.id,
            new_message=query1
        ):
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text'):
                        response1 += part.text
    except Exception as e:
        error1 = str(e)
    
    if error1:
        print(f"❌ ERROR: {error1}")
    elif response1:
        print(f"✅ Response received: {response1[:200]}")
    else:
        print("⚠️ EMPTY RESPONSE - This is the issue!")
    
    # Test 2: Agent with explicit error handling
    print("\n2️⃣ TEST 2: Agent with error handling instructions")
    print("-" * 50)
    
    error_handling_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="ErrorHandlingAgent",
        instruction="""
        Use the load_memory tool to find information.
        If the tool returns data, say what you found.
        If the tool returns nothing, say "No memories found".
        If there's any error, say "Error accessing memories".
        Always provide SOME response.
        """,
        tools=[load_memory]
    )
    
    runner2 = Runner(
        agent=error_handling_agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    session2 = await runner2.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    
    query2 = Content(
        parts=[Part(text="Tell me what you know about me")],
        role="user"
    )
    
    response2 = ""
    error2 = None
    
    try:
        async for event in runner2.run_async(
            user_id=user_id,
            session_id=session2.id,
            new_message=query2
        ):
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text'):
                        response2 += part.text
    except Exception as e:
        error2 = str(e)
    
    if error2:
        print(f"❌ ERROR: {error2}")
    elif response2:
        print(f"✅ Response received: {response2[:200]}")
    else:
        print("⚠️ EMPTY RESPONSE - Agent failing silently!")
    
    # Test 3: Agent without memory tool (control test)
    print("\n3️⃣ TEST 3: Control - Agent without memory tool")
    print("-" * 50)
    
    no_memory_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="NoMemoryAgent",
        instruction="Just respond to the user's question. You don't have access to memories."
    )
    
    runner3 = Runner(
        agent=no_memory_agent,
        app_name="astra",
        session_service=session_service,
        memory_service=memory_service
    )
    
    session3 = await runner3.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    
    query3 = Content(
        parts=[Part(text="What is my name?")],
        role="user"
    )
    
    response3 = ""
    error3 = None
    
    try:
        async for event in runner3.run_async(
            user_id=user_id,
            session_id=session3.id,
            new_message=query3
        ):
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text'):
                        response3 += part.text
    except Exception as e:
        error3 = str(e)
    
    if error3:
        print(f"❌ ERROR: {error3}")
    elif response3:
        print(f"✅ Response received: {response3[:200]}")
    else:
        print("⚠️ EMPTY RESPONSE even without memory tool!")
    
    print(f"""
    
    ═══════════════════════════════════════════════════════════════
    DIAGNOSIS
    ═══════════════════════════════════════════════════════════════
    
    Test 1 (Simple agent): {
        "PASSED" if response1 else 
        "FAILED - Empty response" if not error1 else 
        f"ERROR - {error1[:50]}"
    }
    
    Test 2 (Error handling): {
        "PASSED" if response2 else 
        "FAILED - Empty response" if not error2 else 
        f"ERROR - {error2[:50]}"
    }
    
    Test 3 (No memory): {
        "PASSED" if response3 else 
        "FAILED - Empty response" if not error3 else 
        f"ERROR - {error3[:50]}"
    }
    
    If all tests return empty responses:
    - The issue might be with the Runner or session setup
    - The agent might be timing out
    - There might be a deployment configuration issue
    
    If only memory tests fail:
    - The agent might be failing when processing LoadMemoryResponse
    - The memory tool integration might have a bug
    - The response format might be incompatible
    ═══════════════════════════════════════════════════════════════
    """)


async def main():
    user_id = "ab84d1a0-c3f5-450b-aae3-acd79c520308"
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║   EMPTY RESPONSE DEBUGGER                                 ║
    ╚════════════════════════════════════════════════════════════╝
    
    Testing why the agent returns empty responses when using
    the memory tool, even though memories exist.
    """)
    
    await test_memory_response_handling(user_id)


if __name__ == "__main__":
    asyncio.run(main())
