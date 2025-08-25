"""
Memory Manager API - Handles user-controlled memory operations

This module provides endpoints for users to explicitly save conversations to memory,
view their stored memories, and manage what the AI remembers about them.
"""

import os
import asyncio
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from datetime import datetime
import logging

from google.adk.sessions import VertexAiSessionService
from google.adk.memory import VertexAiMemoryBankService
import vertexai

# Configuration
PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')

# Set up logging
logger = logging.getLogger(__name__)


# --- Pydantic Models ---

class MemoryRequest(BaseModel):
    """Request to save a session to memory"""
    session_id: str
    user_id: str
    app_name: str = "astra"
    tags: Optional[List[str]] = None  # Optional tags for categorization
    
class MemoryListRequest(BaseModel):
    """Request to list user memories"""
    user_id: str
    limit: Optional[int] = 10
    
class MemoryResponse(BaseModel):
    """Response for memory operations"""
    success: bool
    message: str
    session_id: Optional[str] = None
    memory_count: Optional[int] = None
    memories: Optional[List[Dict[str, Any]]] = None
    timestamp: str = datetime.now().isoformat()

class SessionInfo(BaseModel):
    """Information about a session"""
    session_id: str
    user_id: str
    created_at: Optional[str] = None
    message_count: Optional[int] = None
    saved_to_memory: bool = False
    memory_saved_at: Optional[str] = None


# --- Memory Manager Class ---

class MemoryManager:
    """Manages user-controlled memory operations"""
    
    def __init__(self):
        """Initialize services"""
        try:
            self.session_service = VertexAiSessionService(
                project=PROJECT_ID,
                location=LOCATION,
                agent_engine_id=AGENT_ENGINE_ID
            )
            
            self.memory_service = VertexAiMemoryBankService(
                project=PROJECT_ID,
                location=LOCATION,
                agent_engine_id=AGENT_ENGINE_ID
            )
            
            logger.info(f"MemoryManager initialized for project {PROJECT_ID}")
            
        except Exception as e:
            logger.error(f"Failed to initialize MemoryManager: {e}")
            raise
        
    async def save_session_to_memory(self, request: MemoryRequest) -> MemoryResponse:
        """
        Save a specific session to memory bank
        
        This allows users to explicitly choose which conversations to remember
        """
        try:
            logger.info(f"Saving session {request.session_id} for user {request.user_id}")
            
            # Get the session
            session = await self.session_service.get_session(
                app_name=request.app_name,
                user_id=request.user_id,
                session_id=request.session_id
            )
            
            if not session:
                logger.warning(f"Session {request.session_id} not found")
                return MemoryResponse(
                    success=False,
                    message=f"Session {request.session_id} not found"
                )
            
            # Add to memory bank
            await self.memory_service.add_session_to_memory(session)
            
            logger.info(f"Session {request.session_id} successfully saved to memory")
            
            # TODO: Store this information in your database
            # You might want to track which sessions have been saved
            
            return MemoryResponse(
                success=True,
                message="Session successfully saved to memory! The AI will remember this conversation.",
                session_id=request.session_id
            )
            
        except Exception as e:
            logger.error(f"Failed to save session {request.session_id}: {e}")
            return MemoryResponse(
                success=False,
                message=f"Failed to save session: {str(e)}"
            )
    
    async def list_user_memories(self, request: MemoryListRequest) -> MemoryResponse:
        """
        List memories for a user (simplified version)
        
        Note: This is a placeholder. The actual Memory Bank API
        for listing memories may have different capabilities.
        """
        try:
            logger.info(f"Listing memories for user {request.user_id}")
            
            # This is a simplified response
            # In production, you'd query the actual Memory Bank API
            # or maintain your own tracking of saved sessions
            
            memories_info = {
                "user_id": request.user_id,
                "total_memories": 0,
                "message": "Memory listing requires additional API integration"
            }
            
            return MemoryResponse(
                success=True,
                message="Memory information retrieved",
                memory_count=0,
                memories=[memories_info]
            )
            
        except Exception as e:
            logger.error(f"Failed to retrieve memories for user {request.user_id}: {e}")
            return MemoryResponse(
                success=False,
                message=f"Failed to retrieve memories: {str(e)}"
            )
    
    async def check_session_memory_status(
        self, 
        session_id: str, 
        user_id: str, 
        app_name: str = "astra"
    ) -> SessionInfo:
        """
        Check if a session has been saved to memory
        
        This would typically check your database to see if this
        session has been marked as saved
        """
        try:
            # TODO: Query your database to check if this session was saved
            # For now, returning a placeholder
            
            return SessionInfo(
                session_id=session_id,
                user_id=user_id,
                saved_to_memory=False,  # Would check your DB
                created_at=datetime.now().isoformat()
            )
            
        except Exception as e:
            logger.error(f"Failed to check session status: {e}")
            raise
    
    async def batch_save_sessions(
        self, 
        session_ids: List[str], 
        user_id: str, 
        app_name: str = "astra"
    ) -> MemoryResponse:
        """
        Save multiple sessions to memory at once
        
        Useful for bulk operations
        """
        try:
            successful = 0
            failed = 0
            
            for session_id in session_ids:
                request = MemoryRequest(
                    session_id=session_id,
                    user_id=user_id,
                    app_name=app_name
                )
                
                result = await self.save_session_to_memory(request)
                if result.success:
                    successful += 1
                else:
                    failed += 1
            
            return MemoryResponse(
                success=failed == 0,
                message=f"Saved {successful} sessions, {failed} failed",
                memory_count=successful
            )
            
        except Exception as e:
            logger.error(f"Batch save failed: {e}")
            return MemoryResponse(
                success=False,
                message=f"Batch save failed: {str(e)}"
            )


# --- FastAPI Router ---

router = APIRouter(prefix="/api/memory", tags=["memory"])

# Create a singleton instance
memory_manager = None

def get_memory_manager() -> MemoryManager:
    """Get or create the memory manager instance"""
    global memory_manager
    if memory_manager is None:
        memory_manager = MemoryManager()
    return memory_manager


@router.post("/save", response_model=MemoryResponse)
async def save_to_memory(
    request: MemoryRequest,
    manager: MemoryManager = Depends(get_memory_manager)
):
    """
    Save a session to memory bank
    
    This endpoint allows users to explicitly save a conversation
    to their personal memory bank.
    """
    return await manager.save_session_to_memory(request)


@router.post("/list", response_model=MemoryResponse)
async def list_memories(
    request: MemoryListRequest,
    manager: MemoryManager = Depends(get_memory_manager)
):
    """
    List user's memories
    
    Returns information about what the AI remembers for this user.
    """
    return await manager.list_user_memories(request)


@router.get("/session/{session_id}/status", response_model=SessionInfo)
async def check_session_status(
    session_id: str,
    user_id: str,
    app_name: str = "astra",
    manager: MemoryManager = Depends(get_memory_manager)
):
    """
    Check if a session has been saved to memory
    """
    return await manager.check_session_memory_status(session_id, user_id, app_name)


@router.post("/batch-save", response_model=MemoryResponse)
async def batch_save_sessions(
    session_ids: List[str],
    user_id: str,
    app_name: str = "astra",
    manager: MemoryManager = Depends(get_memory_manager)
):
    """
    Save multiple sessions to memory at once
    """
    return await manager.batch_save_sessions(session_ids, user_id, app_name)


@router.get("/health")
async def health_check():
    """Check if the memory service is available"""
    try:
        manager = get_memory_manager()
        return {
            "status": "healthy",
            "service": "memory_manager",
            "project": PROJECT_ID,
            "location": LOCATION,
            "agent_engine_id": AGENT_ENGINE_ID
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")


# --- Standalone Testing ---

async def test_memory_operations():
    """Test memory operations directly"""
    manager = MemoryManager()
    
    # Test data
    test_request = MemoryRequest(
        session_id="5260431413919875072",  # Your test session
        user_id="test-user-memory-demo",
        app_name="astra"
    )
    
    print("Testing memory save...")
    result = await manager.save_session_to_memory(test_request)
    print(f"Result: {result}")
    
    print("\nTesting memory list...")
    list_request = MemoryListRequest(user_id="test-user-memory-demo")
    list_result = await manager.list_user_memories(list_request)
    print(f"List result: {list_result}")


if __name__ == "__main__":
    # Run standalone test
    asyncio.run(test_memory_operations())
