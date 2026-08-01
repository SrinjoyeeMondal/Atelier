"""
Model registry for managing image generation models and their metadata.

This is the config-driven approach mentioned in the PDF:
- Cost gating is a config value per model, not hardcoded logic
- Simple lookup table (model_id → {credit_cost, tier_required})
- Adding/swapping providers is a one-line config change
"""

from typing import Dict, Any, Optional
from models.image import IMAGE_MODELS


class ModelRegistry:
    """Registry for managing available models and their configurations"""
    
    def __init__(self):
        self.models = IMAGE_MODELS
    
    def get_model_info(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Get model information by ID"""
        return self.models.get(model_id)
    
    def get_model_cost(self, model_id: str) -> int:
        """Get credit cost for a model"""
        model = self.models.get(model_id)
        return model["cost"] if model else 0
    
    def get_model_tier(self, model_id: str) -> str:
        """Get required tier for a model"""
        model = self.models.get(model_id)
        return model["tier"] if model else "everyone"
    
    def get_model_provider(self, model_id: str) -> str:
        """Get provider for a model"""
        model = self.models.get(model_id)
        return model["provider"] if model else "unknown"
    
    def is_model_available(self, model_id: str, user_tier: str = "everyone") -> bool:
        """Check if a model is available to a user's tier"""
        model = self.models.get(model_id)
        if not model:
            return False
        
        # Simple tier check - can be expanded
        if model["tier"] == "plus" and user_tier != "plus":
            return False
        
        return True
    
    def get_models_by_tier(self, user_tier: str = "everyone") -> list[Dict[str, Any]]:
        """Get all models available to a user's tier"""
        available_models = []
        
        for model_id, info in self.models.items():
            if self.is_model_available(model_id, user_tier):
                available_models.append({
                    "id": model_id,
                    "cost": info["cost"],
                    "tier": info["tier"],
                    "provider": info["provider"]
                })
        
        return available_models
    
    def get_models_by_provider(self, provider: str) -> list[str]:
        """Get all model IDs for a specific provider"""
        return [
            model_id for model_id, info in self.models.items()
            if info["provider"] == provider
        ]
    
    def get_cheapest_model(self, user_tier: str = "everyone") -> str:
        """Get the cheapest model available to user's tier"""
        available = self.get_models_by_tier(user_tier)
        if not available:
            return "auto-select"
        
        cheapest = min(available, key=lambda m: m["cost"])
        return cheapest["id"]
    
    def add_model(
        self,
        model_id: str,
        cost: int,
        tier: str,
        provider: str
    ):
        """
        Add a new model to the registry.
        This is how you add new providers without code changes.
        """
        self.models[model_id] = {
            "cost": cost,
            "tier": tier,
            "provider": provider
        }
    
    def update_model_cost(self, model_id: str, new_cost: int):
        """Update the credit cost for a model"""
        if model_id in self.models:
            self.models[model_id]["cost"] = new_cost
    
    def remove_model(self, model_id: str):
        """Remove a model from the registry"""
        if model_id in self.models:
            del self.models[model_id]


# Global registry instance
model_registry = ModelRegistry()


def get_registry() -> ModelRegistry:
    """Get the global model registry instance"""
    return model_registry
