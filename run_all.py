"""
Sequential execution script for the complete pipeline
Run this to execute all steps in order
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and display output"""
    print("\n" + "="*60)
    print(f"STEP: {description}")
    print("="*60)
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=False,
            text=True
        )
        print(f"\n[SUCCESS] {description} completed!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n[ERROR] {description} failed!")
        print(f"Error: {e}")
        return False

def main():
    print("="*60)
    print("GENE EXPRESSION CLASSIFICATION PIPELINE")
    print("Sequential Execution")
    print("="*60)
    
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    steps = [
        ("python main.py", "Complete ML Pipeline (Preprocessing + Training)"),
        ("python generate_genetic_markers.py", "Generate Genetic Marker Information"),
    ]
    
    results = []
    for command, description in steps:
        success = run_command(command, description)
        results.append((description, success))
        if not success:
            print(f"\nPipeline stopped at: {description}")
            break
    
    # Summary
    print("\n" + "="*60)
    print("EXECUTION SUMMARY")
    print("="*60)
    for desc, success in results:
        status = "[OK]" if success else "[FAILED]"
        print(f"{status} {desc}")
    
    print("\n" + "="*60)
    print("Next Steps:")
    print("1. Open index.html in a web browser to view the website")
    print("2. Check the models/ folder for saved model files")
    print("3. Review processed_data.csv and labels.csv")
    print("="*60)

if __name__ == "__main__":
    main()

