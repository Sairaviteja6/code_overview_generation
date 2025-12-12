"""
GitHub repository cloning and management
"""

import os
import re
import tempfile
import shutil
import subprocess
from pathlib import Path


def validate_github_url(url):
    """
    Validate GitHub repository URL
    
    Returns:
        tuple: (is_valid, error_message, repo_info)
    """
    if not url or url.strip() == "":
        return False, "Please enter a GitHub URL", None
    
    url = url.strip()
    
    # GitHub URL patterns
    patterns = [
        r'https://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$',
        r'git@github\.com:([^/]+)/([^/]+?)(?:\.git)?$'
    ]
    
    for pattern in patterns:
        match = re.match(pattern, url)
        if match:
            owner, repo = match.groups()
            repo = repo.replace('.git', '')
            return True, None, {
                'owner': owner,
                'repo': repo,
                'url': url
            }
    
    return False, "Invalid GitHub URL format. Use: https://github.com/owner/repo", None


def check_git_installed():
    """Check if Git is installed"""
    try:
        result = subprocess.run(
            ['git', '--version'],
            capture_output=True,
            timeout=5,
            check=True
        )
        return True, None
    except FileNotFoundError:
        return False, "Git is not installed. Please install Git from https://git-scm.com/"
    except subprocess.TimeoutExpired:
        return False, "Git command timed out"
    except Exception as e:
        return False, f"Git check failed: {str(e)}"


def clone_repository(repo_url, progress_callback=None):
    """
    Clone GitHub repository to temporary directory
    
    Args:
        repo_url: GitHub repository URL
        progress_callback: Optional callback function for progress updates
    
    Returns:
        str: Path to cloned repository
    """
    # Check Git installation
    is_installed, error_msg = check_git_installed()
    if not is_installed:
        raise Exception(error_msg)
    
    # Create temporary directory
    temp_dir = tempfile.mkdtemp(prefix='code_analyzer_')
    
    try:
        if progress_callback:
            progress_callback("Cloning repository...")
        
        # Clone with depth 1 for faster cloning
        result = subprocess.run(
            ['git', 'clone', '--depth', '1', repo_url, temp_dir],
            capture_output=True,
            text=True,
            timeout=300,  # 5 minute timeout
            check=True
        )
        
        if progress_callback:
            progress_callback("Clone complete!")
        
        return temp_dir
        
    except subprocess.TimeoutExpired:
        cleanup_temp_directory(temp_dir)
        raise Exception("Repository cloning timed out (>5 minutes)")
    
    except subprocess.CalledProcessError as e:
        cleanup_temp_directory(temp_dir)
        error_msg = e.stderr if e.stderr else str(e)
        
        if "Repository not found" in error_msg or "not found" in error_msg.lower():
            raise Exception("Repository not found. Check URL and ensure repo is public.")
        elif "Authentication" in error_msg or "Permission" in error_msg:
            raise Exception("Authentication failed. Repository might be private.")
        else:
            raise Exception(f"Clone failed: {error_msg}")
    
    except Exception as e:
        cleanup_temp_directory(temp_dir)
        raise Exception(f"Unexpected error: {str(e)}")


def cleanup_temp_directory(temp_dir):
    """Safely remove temporary directory"""
    try:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
    except Exception:
        pass


def extract_repo_name(repo_url):
    """Extract repository name from URL"""
    is_valid, _, repo_info = validate_github_url(repo_url)
    if is_valid and repo_info:
        return repo_info['repo']
    return "repository"


def get_repo_info(temp_dir):
    """Get repository information from cloned repo"""
    try:
        # Get commit count
        result = subprocess.run(
            ['git', 'rev-list', '--count', 'HEAD'],
            cwd=temp_dir,
            capture_output=True,
            text=True,
            timeout=10
        )
        commit_count = int(result.stdout.strip()) if result.returncode == 0 else 0
        
        # Get last commit date
        result = subprocess.run(
            ['git', 'log', '-1', '--format=%ci'],
            cwd=temp_dir,
            capture_output=True,
            text=True,
            timeout=10
        )
        last_commit = result.stdout.strip() if result.returncode == 0 else "Unknown"
        
        # Get branch name
        result = subprocess.run(
            ['git', 'rev-parse', '--abbrev-ref', 'HEAD'],
            cwd=temp_dir,
            capture_output=True,
            text=True,
            timeout=10
        )
        branch = result.stdout.strip() if result.returncode == 0 else "main"
        
        return {
            'commit_count': commit_count,
            'last_commit': last_commit,
            'branch': branch
        }
    except Exception:
        return {
            'commit_count': 0,
            'last_commit': 'Unknown',
            'branch': 'Unknown'
        }