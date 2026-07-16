#!/usr/bin/env python3
"""
Offline Mode - Local knowledge base with FAISS and sentence-transformers
Handles offline search using local cheatsheet and semantic search
"""

import json
import os
import numpy as np
from typing import List, Dict, Tuple, Optional
import pickle
from datetime import datetime

try:
    import faiss
    from sentence_transformers import SentenceTransformer
    DEPENDENCIES_AVAILABLE = True
except ImportError:
    DEPENDENCIES_AVAILABLE = False
    print("Warning: FAISS and sentence-transformers not available. Install with: pip install faiss-cpu sentence-transformers")

class OfflineMode:
    def __init__(self, cheatsheet_file: str = "cheatsheet.json", index_file: str = "faiss_index.pkl"):
        self.cheatsheet_file = cheatsheet_file
        self.index_file = index_file
        self.model = None
        self.index = None
        self.cheatsheet_data = []
        self.embeddings = None
        
        if DEPENDENCIES_AVAILABLE:
            self._load_model()
        
    def _load_model(self):
        """Load the sentence transformer model"""
        try:
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            print(f"Failed to load sentence transformer model: {e}")
            self.model = None
            
    def initialize(self):
        """Initialize the offline mode"""
        if not DEPENDENCIES_AVAILABLE:
            return self._fallback_initialize()
            
        try:
            # Load cheatsheet data
            self._load_cheatsheet()
            
            # Load or create FAISS index
            if os.path.exists(self.index_file) and len(self.cheatsheet_data) > 0:
                self._load_index()
            else:
                self._create_index()
                
        except Exception as e:
            print(f"Offline mode initialization failed: {e}")
            return self._fallback_initialize()
            
    def _fallback_initialize(self):
        """Fallback initialization without FAISS/sentence-transformers"""
        self._load_cheatsheet()
        print("Running in fallback mode (no semantic search)")
        
    def _load_cheatsheet(self):
        """Load cheatsheet data from JSON file"""
        if os.path.exists(self.cheatsheet_file):
            try:
                with open(self.cheatsheet_file, 'r', encoding='utf-8') as f:
                    self.cheatsheet_data = json.load(f)
            except Exception as e:
                print(f"Failed to load cheatsheet: {e}")
                self.cheatsheet_data = []
        else:
            self.cheatsheet_data = []
            
    def _save_cheatsheet(self):
        """Save cheatsheet data to JSON file"""
        try:
            with open(self.cheatsheet_file, 'w', encoding='utf-8') as f:
                json.dump(self.cheatsheet_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Failed to save cheatsheet: {e}")
            
    def _create_index(self):
        """Create FAISS index from cheatsheet data"""
        if not self.model or not self.cheatsheet_data:
            return
            
        try:
            # Prepare texts for embedding
            texts = []
            for item in self.cheatsheet_data:
                # Combine question and answer for better search
                combined_text = f"{item.get('question', '')} {item.get('answer', '')}"
                texts.append(combined_text)
                
            # Generate embeddings
            self.embeddings = self.model.encode(texts)
            
            # Create FAISS index
            dimension = self.embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(self.embeddings)
            self.index.add(self.embeddings.astype('float32'))
            
            # Save index
            self._save_index()
            
        except Exception as e:
            print(f"Failed to create FAISS index: {e}")
            self.index = None
            
    def _load_index(self):
        """Load FAISS index from file"""
        try:
            with open(self.index_file, 'rb') as f:
                index_data = pickle.load(f)
                self.index = index_data['index']
                self.embeddings = index_data['embeddings']
        except Exception as e:
            print(f"Failed to load FAISS index: {e}")
            self.index = None
            
    def _save_index(self):
        """Save FAISS index to file"""
        if self.index is not None:
            try:
                index_data = {
                    'index': self.index,
                    'embeddings': self.embeddings
                }
                with open(self.index_file, 'wb') as f:
                    pickle.dump(index_data, f)
            except Exception as e:
                print(f"Failed to save FAISS index: {e}")
                
    def get_answer(self, query: str) -> str:
        """
        Get answer from local knowledge base
        
        Args:
            query: The search query
            
        Returns:
            Answer string or fallback response
        """
        if not self.cheatsheet_data:
            return self._get_empty_cheatsheet_response(query)
            
        if not DEPENDENCIES_AVAILABLE or not self.model or not self.index:
            return self._fallback_search(query)
            
        try:
            # Generate query embedding
            query_embedding = self.model.encode([query])
            faiss.normalize_L2(query_embedding)
            
            # Search in FAISS index
            k = min(3, len(self.cheatsheet_data))  # Get top 3 results
            scores, indices = self.index.search(query_embedding.astype('float32'), k)
            
            # Get best match
            if len(indices[0]) > 0 and scores[0][0] > 0.3:  # Minimum similarity threshold
                best_idx = indices[0][0]
                best_item = self.cheatsheet_data[best_idx]
                
                result = f"Found in cheatsheet:\n\n"
                result += f"Question: {best_item.get('question', 'N/A')}\n\n"
                result += f"Answer: {best_item.get('answer', 'N/A')}\n\n"
                result += f"Category: {best_item.get('category', 'General')}\n"
                result += f"Similarity: {scores[0][0]:.2f}"
                
                # Add additional results if they're good matches
                for i in range(1, min(len(indices[0]), 3)):
                    if scores[0][i] > 0.2:
                        idx = indices[0][i]
                        item = self.cheatsheet_data[idx]
                        result += f"\n\n--- Related ---\n"
                        result += f"Question: {item.get('question', 'N/A')}\n"
                        result += f"Answer: {item.get('answer', 'N/A')[:200]}..."
                        
                return result
            else:
                return self._get_no_match_response(query)
                
        except Exception as e:
            print(f"Semantic search failed: {e}")
            return self._fallback_search(query)
            
    def _fallback_search(self, query: str) -> str:
        """Fallback to simple text search"""
        query_lower = query.lower()
        matches = []
        
        for item in self.cheatsheet_data:
            question = item.get('question', '').lower()
            answer = item.get('answer', '').lower()
            
            # Simple keyword matching
            if (query_lower in question or 
                query_lower in answer or
                any(word in question for word in query_lower.split() if len(word) > 2)):
                matches.append(item)
                
        if matches:
            best_match = matches[0]
            result = f"Found in cheatsheet (simple search):\n\n"
            result += f"Question: {best_match.get('question', 'N/A')}\n\n"
            result += f"Answer: {best_match.get('answer', 'N/A')}\n\n"
            result += f"Category: {best_match.get('category', 'General')}"
            
            if len(matches) > 1:
                result += f"\n\n--- Other matches ---\n"
                for match in matches[1:3]:  # Show up to 2 more matches
                    result += f"• {match.get('question', 'N/A')}\n"
                    
            return result
        else:
            return self._get_no_match_response(query)
            
    def _get_empty_cheatsheet_response(self, query: str) -> str:
        """Response when cheatsheet is empty"""
        return f"""No cheatsheet entries found.

Query: {query}

To add entries to your cheatsheet:
1. Use online mode to get answers
2. Click "Save" to add them to your local cheatsheet
3. Or use the Cheatsheet Manager (📚 button) to add entries manually

The cheatsheet will be preloaded with common Git, Python, and SQL snippets on first run."""
        
    def _get_no_match_response(self, query: str) -> str:
        """Response when no matches found"""
        return f"""No matching entries found in cheatsheet.

Query: {query}

Suggestions:
1. Try different keywords
2. Use online mode for this query
3. Add this question/answer to your cheatsheet for future reference

Current cheatsheet has {len(self.cheatsheet_data)} entries."""
        
    def save_to_cheatsheet(self, question: str, answer: str, category: str = "General") -> bool:
        """
        Save a question-answer pair to the cheatsheet
        
        Args:
            question: The question
            answer: The answer
            category: Category for organization
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create new entry
            new_entry = {
                "id": len(self.cheatsheet_data) + 1,
                "question": question,
                "answer": answer,
                "category": category,
                "created_at": datetime.now().isoformat(),
                "tags": self._extract_tags(question + " " + answer)
            }
            
            # Add to cheatsheet
            self.cheatsheet_data.append(new_entry)
            
            # Save to file
            self._save_cheatsheet()
            
            # Update FAISS index if available
            if DEPENDENCIES_AVAILABLE and self.model and self.index:
                self._update_index_with_new_entry(new_entry)
                
            return True
            
        except Exception as e:
            print(f"Failed to save to cheatsheet: {e}")
            return False
            
    def _extract_tags(self, text: str) -> List[str]:
        """Extract simple tags from text"""
        # Simple tag extraction - could be improved
        common_terms = ['python', 'javascript', 'git', 'sql', 'html', 'css', 'react', 'node', 'api', 'database']
        text_lower = text.lower()
        return [term for term in common_terms if term in text_lower]
        
    def _update_index_with_new_entry(self, new_entry: Dict):
        """Update FAISS index with new entry"""
        try:
            # Generate embedding for new entry
            combined_text = f"{new_entry['question']} {new_entry['answer']}"
            new_embedding = self.model.encode([combined_text])
            faiss.normalize_L2(new_embedding)
            
            # Add to existing embeddings
            if self.embeddings is None:
                self.embeddings = new_embedding
            else:
                self.embeddings = np.vstack([self.embeddings, new_embedding])
                
            # Recreate index with new data
            dimension = self.embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)
            self.index.add(self.embeddings.astype('float32'))
            
            # Save updated index
            self._save_index()
            
        except Exception as e:
            print(f"Failed to update FAISS index: {e}")
            
    def get_cheatsheet_data(self) -> List[Dict]:
        """Get all cheatsheet data"""
        return self.cheatsheet_data.copy()
        
    def delete_entry(self, entry_id: int) -> bool:
        """Delete an entry from cheatsheet"""
        try:
            # Find and remove entry
            original_length = len(self.cheatsheet_data)
            self.cheatsheet_data = [item for item in self.cheatsheet_data if item.get('id') != entry_id]
            
            if len(self.cheatsheet_data) < original_length:
                # Save updated cheatsheet
                self._save_cheatsheet()
                
                # Recreate index if available
                if DEPENDENCIES_AVAILABLE and self.model:
                    self._create_index()
                    
                return True
            return False
            
        except Exception as e:
            print(f"Failed to delete entry: {e}")
            return False
            
    def update_entry(self, entry_id: int, question: str, answer: str, category: str = "General") -> bool:
        """Update an existing entry"""
        try:
            for item in self.cheatsheet_data:
                if item.get('id') == entry_id:
                    item['question'] = question
                    item['answer'] = answer
                    item['category'] = category
                    item['updated_at'] = datetime.now().isoformat()
                    item['tags'] = self._extract_tags(question + " " + answer)
                    break
            else:
                return False
                
            # Save updated cheatsheet
            self._save_cheatsheet()
            
            # Recreate index if available
            if DEPENDENCIES_AVAILABLE and self.model:
                self._create_index()
                
            return True
            
        except Exception as e:
            print(f"Failed to update entry: {e}")
            return False
