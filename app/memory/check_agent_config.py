#!/usr/bin/env python3
"""
Verify the deployed agent has the memory tool configured
"""

import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

import vertexai
from vertexai import agent_engines

PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT', 'agentlocker-466121')
LOCATION = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')
AGENT_ENGINE_ID = os.getenv('AGENT_ENGINE_ID', '5717733143318888448')


def check_agent_configuration():
    """
    Check if the deployed agent has memory capabilities
    """
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║   CHECKING DEPLOYED AGENT CONFIGURATION                   ║
    ╚════════════════════════════════════════════════════════════╝
    
    Agent Engine ID: {AGENT_ENGINE_ID}
    """)
    
    try:
        # Initialize Vertex AI
        vertexai.init(project=PROJECT_ID, location=LOCATION)
        
        # Get the agent
        agent_resource = f"projects/{PROJECT_ID}/locations/{LOCATION}/reasoningEngines/{AGENT_ENGINE_ID}"
        
        # List all agents to find ours
        agents = list(agent_engines.list(filter=f"display_name=astra"))
        
        if agents:
            agent = agents[0]
            print(f"✅ Found agent: {agent.display_name}")
            print(f"   Resource: {agent.resource_name}")
            print(f"   Created: {agent.create_time}")
            print(f"   Updated: {agent.update_time}")
            
            # Check if we can see the configuration
            if hasattr(agent, 'config'):
                print(f"\n📋 Agent configuration:")
                print(f"   {agent.config}")
            
            print(f"""
            
            ⚠️  NOTE: The agent configuration details might not be 
            fully visible through this API. 
            
            To verify memory is enabled:
            1. Check the Google Cloud Console
            2. Look for Memory Bank settings
            3. Verify the load_memory tool is listed
            """)
        else:
            print("❌ Agent not found")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print(f"""
    
    💡 If memory isn't working, you might need to:
    
    1. Redeploy the agent with the latest configuration:
       cd app
       python deploy_agent.py
    
    2. Or check if Memory Bank is enabled in the Console:
       - Go to Vertex AI > Agent Builder
       - Select your agent
       - Check Memory Bank settings
    """)


if __name__ == "__main__":
    check_agent_configuration()
