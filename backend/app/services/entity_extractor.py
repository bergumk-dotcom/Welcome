"""
Named Entity Recognition (NER) service using Hugging Face transformers
"""

import logging
from typing import Dict, Any, List
from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
import torch

logger = logging.getLogger(__name__)


class EntityExtractor:
    """Service for extracting named entities from text"""
    
    def __init__(self, model_name: str = "dslim/bert-base-NER"):
        """
        Initialize the entity extractor
        
        Args:
            model_name: Name of the Hugging Face NER model to use
        """
        self.model_name = model_name
        self.pipeline = None
        self.device = 0 if torch.cuda.is_available() else -1
        logger.info(f"Entity extractor initialized with model: {model_name}")
        logger.info(f"Using device: {'GPU' if self.device == 0 else 'CPU'}")
    
    def _load_model(self):
        """Lazy load the NER model"""
        if self.pipeline is None:
            try:
                logger.info(f"Loading NER model: {self.model_name}")
                self.pipeline = pipeline(
                    "ner",
                    model=self.model_name,
                    device=self.device,
                    aggregation_strategy="simple"  # Aggregate subword tokens
                )
                logger.info("NER model loaded successfully")
            except Exception as e:
                logger.error(f"Error loading NER model: {str(e)}")
                raise
    
    def extract(self, text: str) -> Dict[str, Any]:
        """
        Extract named entities from text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with extracted entities
        """
        try:
            # Load model if not already loaded
            self._load_model()
            
            # Skip empty text
            if not text or not text.strip():
                return {
                    "entities": [],
                    "entity_counts": {},
                    "organizations": [],
                    "persons": [],
                    "locations": []
                }
            
            # Truncate very long text
            text = text[:512]
            
            # Run NER
            entities = self.pipeline(text)
            
            # Process and categorize entities
            processed = self._process_entities(entities)
            
            return processed
            
        except Exception as e:
            logger.error(f"Error extracting entities: {str(e)}")
            return {
                "entities": [],
                "entity_counts": {},
                "organizations": [],
                "persons": [],
                "locations": [],
                "error": str(e)
            }
    
    def extract_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Extract entities from multiple texts
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            List of entity dictionaries
        """
        try:
            # Load model if not already loaded
            self._load_model()
            
            # Filter and truncate texts
            processed_texts = []
            for text in texts:
                if text and text.strip():
                    processed_texts.append(text[:512])
                else:
                    processed_texts.append("")
            
            # Run batch NER
            results = []
            for text in processed_texts:
                if text:
                    entities = self.pipeline(text)
                    processed = self._process_entities(entities)
                    results.append(processed)
                else:
                    results.append({
                        "entities": [],
                        "entity_counts": {},
                        "organizations": [],
                        "persons": [],
                        "locations": []
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Error extracting batch entities: {str(e)}")
            return [
                {
                    "entities": [],
                    "entity_counts": {},
                    "organizations": [],
                    "persons": [],
                    "locations": [],
                    "error": str(e)
                }
                for _ in texts
            ]
    
    def _process_entities(self, entities: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process and categorize extracted entities
        
        Args:
            entities: Raw entities from the model
            
        Returns:
            Processed entity dictionary
        """
        organizations = []
        persons = []
        locations = []
        all_entities = []
        entity_counts = {}
        
        for entity in entities:
            entity_type = entity.get("entity_group", "").upper()
            entity_text = entity.get("word", "").strip()
            score = entity.get("score", 0.0)
            
            # Skip low confidence entities
            if score < 0.5:
                continue
            
            entity_info = {
                "text": entity_text,
                "type": entity_type,
                "score": score
            }
            
            all_entities.append(entity_info)
            
            # Categorize by type
            if entity_type in ["ORG", "ORGANIZATION"]:
                organizations.append(entity_text)
            elif entity_type in ["PER", "PERSON"]:
                persons.append(entity_text)
            elif entity_type in ["LOC", "LOCATION", "GPE"]:
                locations.append(entity_text)
            
            # Count entity types
            entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1
        
        # Remove duplicates while preserving order
        organizations = list(dict.fromkeys(organizations))
        persons = list(dict.fromkeys(persons))
        locations = list(dict.fromkeys(locations))
        
        return {
            "entities": all_entities,
            "entity_counts": entity_counts,
            "organizations": organizations,
            "persons": persons,
            "locations": locations,
            "total_entities": len(all_entities)
        }
    
    def get_entity_summary(self, entity_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary statistics for extracted entities
        
        Args:
            entity_results: List of entity extraction results
            
        Returns:
            Summary statistics
        """
        if not entity_results:
            return {
                "total_entities": 0,
                "unique_organizations": 0,
                "unique_persons": 0,
                "unique_locations": 0,
                "top_organizations": [],
                "top_persons": [],
                "top_locations": []
            }
        
        # Aggregate all entities
        all_orgs = []
        all_persons = []
        all_locations = []
        
        for result in entity_results:
            all_orgs.extend(result.get("organizations", []))
            all_persons.extend(result.get("persons", []))
            all_locations.extend(result.get("locations", []))
        
        # Count occurrences
        org_counts = {}
        for org in all_orgs:
            org_counts[org] = org_counts.get(org, 0) + 1
        
        person_counts = {}
        for person in all_persons:
            person_counts[person] = person_counts.get(person, 0) + 1
        
        location_counts = {}
        for loc in all_locations:
            location_counts[loc] = location_counts.get(loc, 0) + 1
        
        # Get top entities
        top_orgs = sorted(org_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        top_persons = sorted(person_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        top_locations = sorted(location_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "total_entities": sum(r.get("total_entities", 0) for r in entity_results),
            "unique_organizations": len(org_counts),
            "unique_persons": len(person_counts),
            "unique_locations": len(location_counts),
            "top_organizations": [{"name": name, "count": count} for name, count in top_orgs],
            "top_persons": [{"name": name, "count": count} for name, count in top_persons],
            "top_locations": [{"name": name, "count": count} for name, count in top_locations]
        }


# Singleton instance
entity_extractor = EntityExtractor()