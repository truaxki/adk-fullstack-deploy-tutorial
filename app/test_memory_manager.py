#!/usr/bin/env python3
"""
Test Memory Manager API - Quick test to save a session to memory
"""

import asyncio
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

# Load environment variables
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

from api.memory_manager import MemoryManager, MemoryRequest, MemoryListRequest


async def test_save_existing_session():
    """Test saving your existing test session to memory"""
    
    print("\n" + "="*60)
    print("TESTING MEMORY MANAGER - Save Session to Memory")
    print("="*60)
    
    # Initialize the manager
    manager = MemoryManager()
    print("✅ Memory Manager initialized")
    
    # Test with your existing session from the test output
    test_session_id = "5260431413919875072"
    test_user_id = "test-user-memory-demo"
    
    print(f"\n📝 Attempting to save session to memory:")
    print(f"   Session ID: {test_session_id}")
    print(f"   User ID: {test_user_id}")
    
    # Create request
    request = MemoryRequest(
        session_id=test_session_id,
        user_id=test_user_id,
        app_name="astra",
        tags=["restaurant", "preferences", "austin"]  # Optional tags
    )
    
    # Save to memory
    result = await manager.save_session_to_memory(request)
    
    print(f"\n{'✅' if result.success else '❌'} Result: {result.message}")
    print(f"   Timestamp: {result.timestamp}")
    
    if result.success:
        print("\n🎉 Session successfully saved to memory!")
        print("   The AI will now remember this conversation")
        
        # Test listing memories
        print("\n" + "="*60)
        print("TESTING MEMORY LIST")
        print("="*60)
        
        list_request = MemoryListRequest(user_id=test_user_id)
        list_result = await manager.list_user_memories(list_request)
        
        print(f"✅ Memory list result: {list_result.message}")
    else:
        print("\n⚠️  Failed to save session to memory")
        print("   This might mean the session doesn't exist or has expired")
    
    return result


async def test_with_new_session():
    """Create a new session and immediately save it to memory"""
    
    print("\n" + "="*60)
    print("CREATING NEW SESSION AND SAVING TO MEMORY")
    print("="*60)
    
    from google.adk.sessions import VertexAiSessionService
    from google.adk.agents import LlmAgent
    from google.adk.runners import Runner
    from google.genai.types import Content, Part
    
    # Initialize services
    session_service = VertexAiSessionService(
        project=os.getenv('GOOGLE_CLOUD_PROJECT'),
        location=os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1'),
        agent_engine_id=os.getenv('AGENT_ENGINE_ID')
    )
    
    # Create a simple agent
    agent = LlmAgent(
        model="gemini-2.0-flash",
        name="TestAgent",
        instruction="You are a helpful assistant."
    )
    
    # Create runner
    runner = Runner(
        agent=agent,
        app_name="astra",
        session_service=session_service
    )
    
    # Create new session
    user_id = "test-user-controlled-memory"
    session = await runner.session_service.create_session(
        app_name="astra",
        user_id=user_id
    )
    
    print(f"✅ Created new session: {session.id}")
    
    # Add a simple conversation
    user_message = Content(
        parts=[Part(text="Remember that I prefer Python for coding and I'm working on an AI agent system.")],
        role="user"
    )
    
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=user_message
    ):
        if event.is_final_response():
            print("✅ Added conversation to session")
    
    # Now save this session to memory using the Memory Manager
    manager = MemoryManager()
    
    request = MemoryRequest(
        session_id=session.id,
        user_id=user_id,
        app_name="astra",
        tags=["coding", "preferences", "python"]
    )
    
    result = await manager.save_session_to_memory(request)
    
    print(f"\n{'✅' if result.success else '❌'} Memory save result: {result.message}")
    
    return session.id, result


async def main():
    """Run all tests"""
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║          MEMORY MANAGER API TEST SUITE                    ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Test 1: Save existing session
    print("\n[TEST 1] Save Existing Session")
    result1 = await test_save_existing_session()
    
    # Test 2: Create new session and save
    print("\n[TEST 2] Create New Session and Save")
    session_id, result2 = await test_with_new_session()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Test 1 (Existing Session): {'✅ PASSED' if result1.success else '❌ FAILED'}")
    print(f"Test 2 (New Session): {'✅ PASSED' if result2.success else '❌ FAILED'}")
    
    if result1.success and result2.success:
        print("\n🎉 All tests passed! Memory Manager is working correctly.")
        print("\nNext steps:")
        print("1. Integrate the memory_manager router into your FastAPI app")
        print("2. Add the UI components to your Next.js frontend")
        print("3. Test the full end-to-end flow")
    else:
        print("\n⚠️  Some tests failed. Check the error messages above.")


if __name__ == "__main__":
    asyncio.run(main())
