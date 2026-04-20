"""
Main execution script - runs all three phases sequentially

This script orchestrates the complete AI cognitive routing system demonstration:
1. Phase 1: Vector-based persona matching using ChromaDB
2. Phase 2: Autonomous content generation using LangGraph
3. Phase 3: RAG-based combat engine with prompt injection defense
"""
import sys
import os

# Ensure modules can be imported from the current directory
sys.path.insert(0, os.path.dirname(__file__))

# Import demo functions from each phase
from phase1_routing import demo_routing
from phase2_langgraph import demo_content_engine
from phase3_rag_defense import demo_combat_engine


def main():
    """
    Execute all three phases of the AI cognitive routing system
    
    This function runs each phase sequentially with user prompts between phases
    to allow for observation and understanding of each component.
    """
    # Display banner
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "GRID07 AI COGNITIVE ROUTING SYSTEM" + " " * 24 + "║")
    print("╚" + "═" * 78 + "╝")
    print("\n")
    
    try:
        # Phase 1: Vector-based routing
        # Demonstrates how posts are matched to bot personas using semantic similarity
        demo_routing()
        input("\n⏸️  Press Enter to continue to Phase 2...")
        
        # Phase 2: LangGraph content generation
        # Shows autonomous content creation with multi-step reasoning
        demo_content_engine()
        input("\n⏸️  Press Enter to continue to Phase 3...")
        
        # Phase 3: RAG combat engine
        # Demonstrates context-aware replies and prompt injection defense
        demo_combat_engine()
        
        print("\n\n✅ All phases completed successfully!")
        
    except KeyboardInterrupt:
        # Handle user interruption gracefully
        print("\n\n⚠️  Execution interrupted by user")
        sys.exit(0)
    except Exception as e:
        # Catch and display any errors that occur
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
