"""
FastAPI webhook simulator for the SQRS system.
Provides endpoints for assignment recording and retrieval.
"""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
import time
import threading

app = FastAPI(title="SQRS Webhook Simulator", description="Simulates webhook endpoints for assignment recording")

# In-memory storage for assignments
_assignments = []
_assignments_lock = threading.Lock()

class AssignmentRecord(BaseModel):
    agent_id: str
    interaction_id: str
    channel: str
    timestamp: float
    routing_score: Optional[float] = None
    predicted_pht: Optional[float] = None
    predicted_pcs: Optional[float] = None

class AssignmentResponse(BaseModel):
    status: str
    message: str

@app.post("/assignments", response_model=AssignmentResponse)
async def record_assignment(assignment: AssignmentRecord):
    """
    Record an assignment via webhook.
    
    Args:
        assignment: Assignment record to store
    
    Returns:
        Success response
    """
    with _assignments_lock:
        _assignments.append(assignment.dict())
    
    print(f"Recorded assignment: {assignment.agent_id} -> {assignment.interaction_id}")
    return AssignmentResponse(status="success", message="Assignment recorded")

@app.get("/assignments", response_model=List[AssignmentRecord])
async def get_assignments(limit: int = 50):
    """
    Get recent assignments.
    
    Args:
        limit: Maximum number of assignments to return
    
    Returns:
        List of recent assignments
    """
    with _assignments_lock:
        # Return most recent assignments
        return _assignments[-limit:] if _assignments else []

@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "SQRS Webhook Simulator is running"}

# Test function
def test_webhook():
    """Test webhook functionality."""
    import requests
    import threading
    import time
    
    # Start server in background thread
    def start_server():
        import uvicorn
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")
    
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Wait for server to start
    time.sleep(2)
    
    # Test endpoints
    try:
        # Test root endpoint
        response = requests.get("http://127.0.0.1:8000/")
        assert response.status_code == 200
        
        # Test assignment recording
        assignment_data = {
            "agent_id": "agent_1",
            "interaction_id": "int_1",
            "channel": "Chat",
            "timestamp": time.time()
        }
        
        response = requests.post("http://127.0.0.1:8000/assignments", json=assignment_data)
        assert response.status_code == 200
        
        # Test assignment retrieval
        response = requests.get("http://127.0.0.1:8000/assignments")
        assert response.status_code == 200
        assignments = response.json()
        assert len(assignments) == 1
        
        print("✅ Webhook tests passed")
    except Exception as e:
        print(f"❌ Webhook tests failed: {e}")
    
    # Note: Server will stop when thread ends

if __name__ == "__main__":
    print("Starting SQRS Webhook Simulator...")
    print("Access docs at http://127.0.0.1:8000/docs")
    
    # For manual testing, run: uvicorn src.api.webhook_sim:app --reload