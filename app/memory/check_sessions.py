#!/usr/bin/env python3
"""
List all sessions to see what user IDs have been used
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

# Configuration
PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')


async def main():
    """
    Check what sessions exist for different users
    """
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║   CHECKING EXISTING SESSIONS                              ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    session_service = VertexAiSessionService(
        project=PROJECT_ID,
        location=LOCATION,
        agent_engine_id=AGENT_ENGINE_ID
    )
    
    # Test users to check
    test_users = [
        "vertex-ai",
        "test-user-memory-demo",
        "test-ui-user-001",
        # Add any Supabase UUIDs you know here
    ]
    
    for user_id in test_users:
        print(f"\n👤 Checking user: {user_id}")
        print("-" * 40)
        
        try:
            # Try to list sessions for this user
            # Note: This might not work directly, but let's try
            sessions = []
            
            # Create a test session to see if user exists
            test_session = await session_service.create_session(
                app_name="astra",
                user_id=user_id
            )
            
            if test_session:
                print(f"   ✅ Can create sessions for this user")
                print(f"   Session ID: {test_session.id}")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("""
    
    ═══════════════════════════════════════════════════════════════
    NOTE: The actual user ID from your Supabase might be different.
    
    To find your real user ID:
    1. Check your browser's Network tab when you send a message
    2. Look for the user_id in the request payload
    3. Or check your Supabase auth.users table
    ═══════════════════════════════════════════════════════════════
    """)


if __name__ == "__main__":
    asyncio.run(main())
