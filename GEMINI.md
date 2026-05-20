# RecEngine: Continuous Learning Discovery System

## Architectural Vision
RecEngine is a dynamic product discovery platform that mimics the predictive behavior of Amazon and Flipkart. Unlike static systems, it **learns in real-time** from user search intent, building a temporary interest profile to surface relevant products and accessories before the user even knows they need them.

## Core Mandates
- **Continuous Learning**: Every search term is logged and processed by the ML engine to refine the user's "Interest Vector."
- **Universal Discovery**: Unified search results that blend direct matches with semantically related accessories (e.g., searching "Watch" returns both the device and its straps/cases).
- **Proactive Personalization**: A dedicated "Inspired by your Searches" feed that updates instantly as the user explores the catalog.
- **Natural Language Fluency**: Full support for pluralization, synonyms, and category-level intent (e.g., "phones", "gaming", "fitness").

## Technical Stack
- **AI/ML**: Scikit-Learn TF-IDF + Cosine Similarity for semantic mapping.
- **Database**: MongoDB for high-speed interaction logging and flexible product metadata.
- **Backend**: FastAPI (Python) for low-latency recommendation serving.
- **Frontend**: React (Tailwind CSS) for a high-density, modern discovery dashboard.

## Implementation Status
- [x] Massive 15,000+ item accessory-rich catalog.
- [x] Unified "Search + Suggestion" results feed.
- [x] Smart stemming for plural/singular search terms.
- [x] Real-time session-based learning (Active).
