"""
Quick test to verify user ID mapping
Add this temporarily to your backend to debug
"""

# Add this logging to your backend API endpoint that handles chat
import logging

def log_user_info(user_id: str, session_id: str):
    """
    Add this to your chat endpoint to see what's being sent
    """
    logging.info(f"""
    ========================================
    MEMORY DEBUG INFO:
    User ID from request: {user_id}
    Session ID: {session_id}
    ========================================
    """)
    
    # Also log to console for immediate visibility
    print(f"""
    🔍 MEMORY DEBUG:
    - User ID: {user_id}
    - Session ID: {session_id}
    - This is what's being sent to Memory Bank
    """)
    
    return user_id, session_id


# Example of where to add this in your chat endpoint:
"""
async def handle_chat_message(request):
    user_id = request.get('user_id')  # or however you get it
    session_id = request.get('session_id')
    
    # ADD THIS DEBUG LINE
    log_user_info(user_id, session_id)
    
    # Rest of your code...
"""
