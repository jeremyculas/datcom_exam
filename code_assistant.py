"""
Task 3.4: Self-Healing Code Assistant
Main entry point for the code assistant.
"""

from src.code_assistant.assistant import CodeAssistant


def main():
    """Main code assistant interface."""
    assistant = CodeAssistant()
    
    print("\n" + "="*70)
    print("🤖 SELF-HEALING CODE ASSISTANT")
    print("="*70)
    print("\nThis assistant will:")
    print("  ✓ Generate code from natural language")
    print("  ✓ Write code to disk and run tests")
    print("  ✓ Automatically fix errors (up to 3 attempts)")
    print("  ✓ Stream progress in real-time")
    print("\n💡 Examples:")
    print("  - 'write quicksort in Python'")
    print("  - 'create a fibonacci function in Rust'")
    print("  - 'write a function to check if a string is a palindrome'")
    print("\nType 'exit' to quit\n")
    print("="*70)
    
    while True:
        task = input("\n🎯 Coding task: ").strip()
        
        if not task:
            continue
        
        if task.lower() in ['exit', 'quit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        # Generate and test code
        result = assistant.generate_and_test(task, max_attempts=3)
        
        # Final summary already printed by generate_and_test
        # Just wait for next input
        print("\n" + "="*70)


if __name__ == "__main__":
    main()

