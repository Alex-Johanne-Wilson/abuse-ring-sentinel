"""
Execution script to generate synthetic payment data and run complete validation.
"""

import sys
import time
from generator import generate_and_save_data
from validate_data import validate_dataset
import config


def main():
    print("=" * 80)
    print("STARTING SYNTHETIC PAYMENT DATA GENERATION (PHASE 1)")
    print("=" * 80)
    start_time = time.time()
    
    # 1. Generate & save dataset
    df = generate_and_save_data(seed=config.DEFAULT_RANDOM_SEED)
    
    elapsed = time.time() - start_time
    print(f"Data generation completed in {elapsed:.2f} seconds.")
    
    # 2. Run comprehensive validation
    print("\nRunning dataset validation and leakage verification...")
    validate_dataset(df)


if __name__ == "__main__":
    main()
