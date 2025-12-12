"""
File system scanner for analyzing directory structures
"""

import os
from pathlib import Path
from config import CODE_EXTENSIONS, IGNORE_DIRS, MAX_FILE_SIZE_MB


def is_code_file(filename):
    """Check if file is a code file based on extension"""
    ext = Path(filename).suffix.lower()
    return ext in CODE_EXTENSIONS


def read_file_content(filepath, max_size_mb=MAX_FILE_SIZE_MB):
    """
    Safely read file content with size limit
    """
    try:
        file_size = os.path.getsize(filepath)
        max_size = max_size_mb * 1024 * 1024
        
        if file_size > max_size:
            return f"[File too large: {file_size / (1024*1024):.2f} MB - Skipped]"
        
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        return f"[Error reading file: {str(e)}]"


def scan_directory(directory_path, max_depth=10, current_depth=0):
    """
    Recursively scan directory and build structure
    """
    if current_depth >= max_depth:
        return None
    
    try:
        result = {
            'path': directory_path,
            'name': Path(directory_path).name or Path(directory_path).parts[-1],
            'files': [],
            'folders': []
        }
        
        with os.scandir(directory_path) as entries:
            for entry in entries:
                try:
                    if entry.name.startswith('.') and entry.name not in ['.env', '.gitignore']:
                        continue
                    
                    if entry.is_file(follow_symlinks=False):
                        if is_code_file(entry.name):
                            result['files'].append({
                                'name': entry.name,
                                'path': entry.path,
                                'extension': Path(entry.name).suffix.lower()
                            })
                    
                    elif entry.is_dir(follow_symlinks=False):
                        if entry.name in IGNORE_DIRS:
                            continue
                        subdir = scan_directory(entry.path, max_depth, current_depth + 1)
                        if subdir and (subdir['files'] or subdir['folders']):
                            result['folders'].append(subdir)
                
                except (PermissionError, Exception):
                    continue
        
        return result
    except Exception:
        return None


def count_all_files(structure):
    """Count total number of code files in structure"""
    count = len(structure.get('files', []))
    for folder in structure.get('folders', []):
        count += count_all_files(folder)
    return count


def get_file_stats(structure):
    """Get statistics about files in structure"""
    stats = {
        'total_files': 0,
        'file_types': {},
        'total_folders': 0,
        'total_size_mb': 0
    }
    
    def collect_stats(struct):
        stats['total_folders'] += len(struct.get('folders', []))
        
        for file_info in struct.get('files', []):
            stats['total_files'] += 1
            
            ext = file_info['extension']
            file_type = CODE_EXTENSIONS.get(ext, 'Other')
            stats['file_types'][file_type] = stats['file_types'].get(file_type, 0) + 1
            
            try:
                size_mb = os.path.getsize(file_info['path']) / (1024 * 1024)
                stats['total_size_mb'] += size_mb
            except:
                pass
        
        for folder in struct.get('folders', []):
            collect_stats(folder)
    
    collect_stats(structure)
    return stats