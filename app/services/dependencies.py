import json
import os
import pickle

def load_network_state(path: str = "models/network_state.pkl"):
    """Load pre‑computed point‑in‑time network aggregates.
    Raises FileNotFoundError if the file does not exist, because the API must
    report an unavailable dependency rather than silently falling back."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Network state file not found at {path}")
    with open(path, "rb") as f:
        return pickle.load(f)
