"""Simple test to check if computer server is running and accessible."""

import asyncio
from computer import Computer


async def test():
    print("Testing connection to computer server...")
    
    try:
        computer = Computer(
            os_type="linux",
            use_host_computer_server=True,
        )
        
        await computer.run()
        print("✓ Successfully connected to computer server!")
        
        # Take a screenshot to test
        print("Taking a screenshot...")
        screenshot = await computer.interface.screenshot()
        
        # Save it
        with open("/tmp/test_screenshot.png", "wb") as f:
            f.write(screenshot)
        
        print(f"✓ Screenshot saved to: /tmp/test_screenshot.png")
        print(f"✓ Screenshot size: {len(screenshot)} bytes")
        
        # Get screen size
        screen_size = await computer.interface.get_screen_size()
        print(f"✓ Screen size: {screen_size}")
        
        print("\n✅ All tests passed! Your computer server is working correctly.")
        print("\nYou can now run: python edge_browser_automation.py")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure computer server is running:")
        print("   python -m computer_server")
        print("2. Check that no firewall is blocking port 7777")
        print("3. Make sure the computer server started without errors")


if __name__ == "__main__":
    asyncio.run(test())

