import subprocess
import os
import sys

def execute_git_command(args, description):
    print(f"Running git: {description}...")
    try:
        res = subprocess.run(["git"] + args, capture_output=True, text=True, check=True)
        print(res.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error during {description}: {e.stderr}")
        # Non-fatal during setups
        
def push_repository_commits():
    # Setup username / email if not active
    execute_git_command(["config", "user.name", "Velaga Sasank"], "Setting name")
    execute_git_command(["config", "user.email", "23bce8707.sasank@vitapstudent.ac.in"], "Setting email")
    
    # Check if origin is already set
    try:
        origin_check = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True)
        if origin_check.returncode != 0:
            execute_git_command([
                "remote", "add", "origin", 
                "https://github.com/sasank8707/AI-Powered-Behavioral-Anomaly-Detection.git"
            ], "Adding origin")
        else:
            print("Git origin remote already exists.")
    except Exception as e:
        print(f"Origin setup check skipped: {e}")
        
    # Phase 1: Setup and Data Generation
    execute_git_command(["add", "requirements.txt", "README.md"], "Adding initial docs")
    execute_git_command(["add", "data/generate_data.py", "data/feature_engineering.py"], "Adding data pipeline")
    try:
        execute_git_command(["commit", "-m", "Initial project setup and synthetic telemetry data pipeline"], "Committing setup")
    except Exception:
        pass
        
    # Phase 2: Models and Explainability
    execute_git_command(["add", "models/train_models.py", "models/detect.py", "models/explain.py"], "Adding model scripts")
    try:
        execute_git_command(["commit", "-m", "Implement Isolation Forest training and explainability logic"], "Committing models")
    except Exception:
        pass
        
    # Phase 3: Dashboard and Backend
    execute_git_command(["add", "server/app.py", "dashboard/"], "Adding server and web UI files")
    try:
        execute_git_command(["commit", "-m", "Implement Flask backend API and live monitoring dashboard UI"], "Committing server")
    except Exception:
        pass
        
    # Phase 4: Final Docs and Slides
    execute_git_command(["add", "scripts/generate_docs.py"], "Adding documentation scripts")
    try:
        execute_git_command(["commit", "-m", "Add automated report and presentation generator"], "Committing generator")
    except Exception:
        pass
        
    print("\nLocal commits generated. Ready to push to remote.")

if __name__ == "__main__":
    push_repository_commits()
