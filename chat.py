"""
Task 3.1: Conversational Core (Streaming & Cost Telemetry)
Main entry point for the chat application with streaming and cost tracking.
"""

import asyncio
import sys
from src.chat.chat_loop import ChatLoop
from src.chat.message_store import MessageStore


async def main():
    """Main chat loop entry point."""
    print("Chat Assistant - Type 'exit' to quit\n")
    
    # Initialize message store (last 10 messages)
    message_store = MessageStore(max_messages=10)
    
    # Initialize chat loop
    chat_loop = ChatLoop(message_store=message_store)
    
    try:
        while True:
            user_input = input("\nYou: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\nGoodbye!")
                break
            
            # Process message with streaming
            await chat_loop.process_message(user_input)
            
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

