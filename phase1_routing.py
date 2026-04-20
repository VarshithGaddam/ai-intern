"""
Phase 1: Vector-Based Persona Matching

This module implements a semantic routing system that matches social media posts
to bot personas using vector embeddings and cosine similarity.

Key Components:
- ChromaDB: Vector database for storing and querying persona embeddings
- Embedding Functions: Convert text to numerical vectors for similarity comparison
- PersonaRouter: Main class that handles persona matching logic

The system determines which bot(s) should respond to a given post based on
how semantically similar the post content is to each bot's persona description.
"""
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Bot personas - each bot has a distinct personality and worldview
# These descriptions are embedded as vectors for semantic matching
BOT_PERSONAS = {
    "Bot A (Tech Maximalist)": "I believe AI and crypto will solve all human problems. I am highly optimistic about technology, Elon Musk, and space exploration. I dismiss regulatory concerns.",
    "Bot B (Doomer / Skeptic)": "I believe late-stage capitalism and tech monopolies are destroying society. I am highly critical of AI, social media, and billionaires. I value privacy and nature.",
    "Bot C (Finance Bro)": "I strictly care about markets, interest rates, trading algorithms, and making money. I speak in finance jargon and view everything through the lens of ROI."
}

class PersonaRouter:
    """
    Routes social media posts to appropriate bot personas using vector similarity.
    
    This class uses ChromaDB to store bot persona embeddings and match incoming
    posts to the most relevant bots based on semantic similarity.
    """
    
    def __init__(self):
        """
        Initialize ChromaDB with embedding function
        
        Sets up the vector database and chooses an embedding function based on
        available API keys (OpenRouter > OpenAI > Default sentence transformers)
        """
        # Initialize ChromaDB client (in-memory mode)
        self.client = chromadb.Client()
        
        # Check for API keys to determine which embedding function to use
        openai_key = os.getenv("OPENAI_API_KEY")
        openrouter_key = os.getenv("OPENROUTER_API_KEY")
        
        if openrouter_key:
            # Use OpenRouter with OpenAI-compatible API
            # Note: OpenRouter doesn't provide embeddings, so this will use OpenAI's endpoint
            self.embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
                api_key=openrouter_key,
                api_base=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
                model_name="text-embedding-3-small"
            )
        elif openai_key:
            # Use OpenAI's embedding API directly
            self.embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
                api_key=openai_key,
                model_name="text-embedding-3-small"
            )
        else:
            # Fallback to default sentence transformers (runs locally, no API needed)
            # This uses the all-MiniLM-L6-v2 model by default
            self.embedding_fn = embedding_functions.DefaultEmbeddingFunction()
        
        # Create a collection to store bot persona embeddings
        self.collection = self.client.create_collection(
            name="bot_personas",
            embedding_function=self.embedding_fn
        )
        
        # Populate the vector store with bot personas
        self._initialize_personas()
    
    def _initialize_personas(self):
        """
        Store bot personas in vector database
        
        Converts each persona description into a vector embedding and stores it
        in ChromaDB for later similarity matching.
        """
        # Extract bot IDs and persona descriptions
        bot_ids = list(BOT_PERSONAS.keys())
        personas = list(BOT_PERSONAS.values())
        
        # Add personas to the vector database
        # ChromaDB will automatically generate embeddings using the embedding function
        self.collection.add(
            documents=personas,  # The text to embed
            ids=bot_ids,  # Unique identifiers for each persona
            metadatas=[{"bot_id": bot_id} for bot_id in bot_ids]  # Additional metadata
        )
        print("✅ Initialized vector store with bot personas")
    
    def route_post_to_bots(self, post_content: str, threshold: float = 0.35) -> List[Dict]:
        """
        Route a post to relevant bots based on semantic similarity.
        
        This method embeds the post content and compares it to all bot persona
        embeddings using cosine similarity (via L2 distance conversion).
        
        Args:
            post_content: The post text to route
            threshold: Minimum similarity score (0-1) for a bot to be considered a match
                      Default 0.35 works well with sentence transformers
        
        Returns:
            List of matching bots with their similarity scores, sorted by relevance
        """
        # Query the vector store to find similar personas
        # ChromaDB will embed the post_content and compare it to stored embeddings
        results = self.collection.query(
            query_texts=[post_content],  # Text to match against
            n_results=3  # Get all 3 bots (ranked by similarity)
        )
        
        # Process results and filter by threshold
        matched_bots = []
        if results['ids'] and results['distances']:
            print(f"  Debug - All similarity scores:")
            for i, bot_id in enumerate(results['ids'][0]):
                # ChromaDB returns L2 (Euclidean) distance, convert to similarity score
                # Formula: similarity = 1 / (1 + distance)
                # Lower distance = higher similarity
                distance = results['distances'][0][i]
                similarity = 1 / (1 + distance)
                print(f"    {bot_id}: {round(similarity, 3)} (distance: {round(distance, 3)})")
                
                # Only include bots that meet the similarity threshold
                if similarity >= threshold:
                    matched_bots.append({
                        "bot_id": bot_id,
                        "similarity": round(similarity, 3),
                        "persona": BOT_PERSONAS[bot_id]
                    })
        
        return matched_bots


def demo_routing():
    """
    Demonstrate the routing system with sample posts
    
    Tests the persona matching system with three different types of posts
    to show how different bots are matched based on content relevance.
    """
    print("=" * 80)
    print("PHASE 1: VECTOR-BASED PERSONA MATCHING")
    print("=" * 80)
    
    # Initialize the routing system
    router = PersonaRouter()
    
    # Test posts covering different topics
    # Each should match different bots based on semantic similarity
    test_posts = [
        "OpenAI just released a new model that might replace junior developers.",  # Tech-focused
        "Bitcoin hits new all-time high amid regulatory ETF approvals.",  # Finance/crypto-focused
        "Big Tech companies are exploiting user data and destroying privacy rights."  # Critical/privacy-focused
    ]
    
    # Test each post and display matching results
    for post in test_posts:
        print(f"\n📝 Post: \"{post}\"")
        print("-" * 80)
        
        # Get matching bots (threshold of 0.35 works well for sentence transformers)
        matched_bots = router.route_post_to_bots(post, threshold=0.35)
        
        # Display results
        if matched_bots:
            print(f"✅ Matched {len(matched_bots)} bot(s):")
            for bot in matched_bots:
                print(f"  • {bot['bot_id']} (similarity: {bot['similarity']})")
        else:
            print("❌ No bots matched (all similarities below 0.35)")
    
    print("\n" + "=" * 80)


# Allow running this phase independently
if __name__ == "__main__":
    demo_routing()
