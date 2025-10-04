"""Script to control Edge browser and type in a search query."""

import asyncio
import logging
import os
from pathlib import Path

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

from computer import Computer
from agent import ComputerAgent

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    """Control Edge browser to type a search query."""
    print("\n=== Edge Browser Automation ===\n")
    print("This script will:")
    print("1. Connect to your local desktop")
    print("2. Use AI to type your search query in the Edge browser")
    print("\nMake sure:")
    print("- The Computer Server is running (python -m computer_server)")
    print("- Edge browser is open with https://people.qlu.ai/search/conversation/new")
    print("\n" + "="*50 + "\n")
    
    try:
        # Create a Computer instance that connects to your local desktop
        # This will control your actual desktop, not a VM
        computer = Computer(
            os_type="linux",  # You're on Linux
            use_host_computer_server=True,  # Connect to your local desktop
            verbosity=logging.INFO,
        )
        
        # Create an AI agent to control the computer
        # You can use different models - here are some options:
        agent = ComputerAgent(
            # Option 1: Google Gemini (requires GEMINI_API_KEY in your .env)
            model="gemini/gemini-2.0-flash-exp",
            
            # Option 2: OpenAI (requires OPENAI_API_KEY in your .env)
            # model="openai/computer-use-preview",
            
            # Option 3: Anthropic Claude (requires ANTHROPIC_API_KEY in your .env)
            # model="anthropic/claude-3-5-sonnet-20241022",
            
            # Option 4: Any other model from the CUA Model Zoo
            # model="openrouter/z-ai/glm-4.5v",  # requires OPENROUTER_API_KEY
            
            tools=[computer],
            verbosity=logging.INFO,
            only_n_most_recent_images=2,
            max_trajectory_budget=2.0,  # Limit cost to $2
        )
        
        # Initialize the computer connection
        await computer.run()
        print("✓ Connected to your desktop\n")
        
        # The task we want the agent to perform
        task = """
        I need you to:
        1. Look at the current screen - Edge browser should be open at https://people.qlu.ai/search/conversation/new
        2. Find the text input field on this page
        3. Click on it to focus
        4. Type exactly this: "Find me CEOs for a Generative AI company in US"
        5. Confirm it was typed correctly
        """
        
        print(f"Executing task:\n{task}\n")
        print("="*50 + "\n")
        
        # Create the conversation history
        history = [{"role": "user", "content": task}]
        
        # Run the agent
        async for result in agent.run(history, stream=False):
            # Print the agent's actions and responses
            for item in result.get("output", []):
                if item.get("type") == "message":
                    content = item.get("content", [])
                    for content_part in content:
                        if content_part.get("text"):
                            print(f"\n🤖 Agent: {content_part.get('text')}\n")
                            
                elif item.get("type") == "computer_call":
                    action = item.get("action", {})
                    action_type = action.get("type", "")
                    print(f"⚙️  Computer Action: {action_type}")
                    
                    # Print more details about the action
                    if action_type == "type":
                        print(f"   Typing: {action.get('text', '')}")
                    elif action_type in ["left_click", "right_click", "double_click"]:
                        print(f"   Clicking at: ({action.get('x', 0)}, {action.get('y', 0)})")
                    elif action_type == "mouse_move":
                        print(f"   Moving mouse to: ({action.get('x', 0)}, {action.get('y', 0)})")
        
        print("\n" + "="*50)
        print("✅ Task completed!")
        print("="*50 + "\n")
        
    except Exception as e:
        logger.error(f"Error: {e}")
        import traceback
        traceback.print_exc()
        print("\n⚠️  Troubleshooting:")
        print("1. Make sure the computer server is running:")
        print("   python -m computer_server")
        print("2. Make sure you have API keys set in .env file:")
        print("   GEMINI_API_KEY=your_key_here")
        print("   (or OPENAI_API_KEY or ANTHROPIC_API_KEY)")
        print("3. Make sure Edge browser is open at the correct URL\n")


if __name__ == "__main__":
    asyncio.run(main())

