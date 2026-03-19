"""
ML-based scheduler prediction module with lazy loading and error handling.
"""
from joblib import load
import os
import logging
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_PATH = os.path.join("dl_model", "model.pkl")

# Lazy loading - model is loaded only when first used
_model = None


def load_model():
    """Load the trained model. Creates a new model if file doesn't exist."""
    global _model
    
    if _model is not None:
        return _model
    
    if not os.path.exists(MODEL_PATH):
        logger.warning(f"Model file not found at {MODEL_PATH}")
        logger.info("Training a new model...")
        from dl_model.train_model import train_and_save_model
        train_and_save_model()
    
    try:
        _model = load(MODEL_PATH)
        logger.info("Model loaded successfully")
        return _model
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise


def predict_scheduler(avg_burst: float, cpu_load: float) -> str:
    """
    Predict the best scheduling algorithm based on workload characteristics.
    
    Args:
        avg_burst: Average burst time of tasks
        cpu_load: Current CPU load percentage (0-100)
    
    Returns:
        Predicted algorithm name: "FCFS", "SJF", "RR", "PRIORITY", or "HYBRID"
    
    Raises:
        ValueError: If inputs are invalid
    """
    # Input validation
    if avg_burst <= 0:
        raise ValueError(f"avg_burst must be positive, got {avg_burst}")
    if not 0 <= cpu_load <= 100:
        raise ValueError(f"cpu_load must be between 0-100, got {cpu_load}")
    
    model = load_model()
    
    try:
        prediction = model.predict([[avg_burst, cpu_load]])[0]
        logger.info(f"Predicted algorithm: {prediction} for avg_burst={avg_burst}, cpu_load={cpu_load}")
        return prediction
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        # Fallback to simple heuristic
        return fallback_prediction(avg_burst, cpu_load)


def fallback_prediction(avg_burst: float, cpu_load: float) -> str:
    """Simple rule-based fallback if ML model fails."""
    if cpu_load < 40:
        return "FCFS"
    elif cpu_load < 70:
        return "RR"
    else:
        return "SJF" if avg_burst < 4 else "PRIORITY"


def get_model_info() -> dict:
    """Return information about the loaded model."""
    model = load_model()
    return {
        "model_type": type(model).__name__,
        "model_path": MODEL_PATH,
        "classes": list(model.classes_) if hasattr(model, 'classes_') else None
    }
