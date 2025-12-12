"""
README Generator with ML Quality Metrics
Generates comprehensive documentation with code quality analysis
"""

from datetime import datetime
from pathlib import Path
from config import CODE_EXTENSIONS, ENABLE_ML_ANALYSIS


def calculate_quality_stats(structure):
    """Calculate aggregate quality statistics across all files"""
    quality_scores = []
    excellent_count = 0
    good_count = 0
    fair_count = 0
    poor_count = 0
    total_smells = 0
    
    def collect_quality_data(struct):
        nonlocal excellent_count, good_count, fair_count, poor_count, total_smells
        
        for file_info in struct.get('files', []):
            analysis = file_info.get('analysis', {})
            ml_quality = analysis.get('ml_quality', {})
            
            if ml_quality.get('quality_score'):
                score = ml_quality['quality_score']
                quality_scores.append(score)
                
                if score >= 85:
                    excellent_count += 1
                elif score >= 70:
                    good_count += 1
                elif score >= 50:
                    fair_count += 1
                else:
                    poor_count += 1
                
                if ml_quality.get('code_smells'):
                    total_smells += len(ml_quality['code_smells'])
        
        for folder in struct.get('folders', []):
            collect_quality_data(folder)
    
    collect_quality_data(structure)
    
    return {
        'total_analyzed': len(quality_scores),
        'avg_quality': sum(quality_scores) / len(quality_scores) if quality_scores else 0,
        'excellent_count': excellent_count,
        'good_count': good_count,
        'fair_count': fair_count,
        'poor_count': poor_count,
        'total_smells': total_smells,
        'quality_scores': quality_scores
    }


def generate_quality_badge(quality_score):
    """Generate quality badge markdown"""
    if quality_score >= 85:
        return "![Quality](https://img.shields.io/badge/Quality-Excellent-brightgreen)"
    elif quality_score >= 70:
        return "![Quality](https://img.shields.io/badge/Quality-Good-green)"
    elif quality_score >= 50:
        return "![Quality](https://img.shields.io/badge/Quality-Fair-yellow)"
    else:
        return "![Quality](https://img.shields.io/badge/Quality-Needs_Work-red)"


def generate_main_readme(structure, project_overview, all_analyses, quality_stats=None):
    """Generate comprehensive main project README with quality metrics"""
    
    project_name = project_overview.get('project_name', 'Project Documentation')
    
    md = f"""# 📚 {project_name}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Analysis Engine:** Google Gemini AI + ML Quality Metrics

---

## 🎯 Project Overview

**Type:** {project_overview.get('project_type', 'N/A')}

**Purpose:** {project_overview.get('purpose', 'N/A')}

**Architecture:** {project_overview.get('architecture', 'N/A')}

"""
    
    # Tech Stack
    tech_stack = project_overview.get('tech_stack', [])
    if tech_stack:
        md += "### 🛠️ Tech Stack\n\n"
        for tech in tech_stack:
            md += f"- {tech}\n"
        md += "\n"
    
    # Key Features
    if project_overview.get('key_features'):
        md += "### ✨ Key Features\n\n"
        for feature in project_overview['key_features']:
            md += f"- {feature}\n"
        md += "\n"
    
    # Quality Metrics Section
    if quality_stats and quality_stats['total_analyzed'] > 0 and ENABLE_ML_ANALYSIS:
        md += """---

## 📊 Code Quality Metrics

"""
        avg_quality = quality_stats['avg_quality']
        badge = generate_quality_badge(avg_quality)
        
        md += f"{badge}\n\n"
        md += f"**Overall Quality Score:** {avg_quality:.1f}/100\n\n"
        
        md += "### Quality Distribution\n\n"
        md += f"- 🟢 **Excellent** (≥85): {quality_stats['excellent_count']} files\n"
        md += f"- 🟡 **Good** (70-84): {quality_stats['good_count']} files\n"
        md += f"- 🟠 **Fair** (50-69): {quality_stats['fair_count']} files\n"
        md += f"- 🔴 **Needs Work** (<50): {quality_stats['poor_count']} files\n\n"
        
        md += f"**Total Code Smells Detected:** {quality_stats['total_smells']}\n\n"
        
        if quality_stats['poor_count'] > 0:
            md += "⚠️ **Action Required:** Some files need refactoring to improve maintainability.\n\n"
        elif avg_quality >= 85:
            md += "✅ **Excellent!** This codebase maintains high quality standards.\n\n"
    
    md += """---

## 📂 Project Structure

"""
    
    # Generate tree structure
    md += "```\n"
    
    def add_tree_structure(struct, level=0):
        nonlocal md
        indent = "  " * level
        
        if level == 0:
            md += f"{struct['name']}/\n"
        
        # Files
        for file_info in struct.get('files', []):
            icon = CODE_EXTENSIONS.get(file_info['extension'], '📄').split()[0]
            md += f"{indent}├── {icon} {file_info['name']}\n"
        
        # Folders
        folders = struct.get('folders', [])
        for idx, folder in enumerate(folders):
            is_last = (idx == len(folders) - 1) and not struct.get('files')
            prefix = "└──" if is_last else "├──"
            file_count = len(folder.get('files', []))
            md += f"{indent}{prefix} 📁 {folder['name']}/ ({file_count} files)\n"
    
    add_tree_structure(structure)
    md += "```\n\n"
    
    md += """---

## 📋 Module Documentation

Each folder contains detailed README.md with:
- File-by-file analysis
- Function and class documentation
- Code quality metrics
- Security and performance notes

"""
    
    def list_module_folders(struct, level=0):
        nonlocal md
        indent = "  " * level
        
        for folder in struct.get('folders', []):
            folder_analysis = all_analyses.get(folder['path'], {})
            file_count = len(folder.get('files', []))
            
            md += f"{indent}- **📁 {folder['name']}/** ({file_count} files)\n"
            
            purpose = folder_analysis.get('purpose', 'N/A')
            md += f"{indent}  - {purpose}\n"
            
            # Add quality summary if available
            if folder_analysis.get('quality_summary') and ENABLE_ML_ANALYSIS:
                md += f"{indent}  - {folder_analysis['quality_summary']}\n"
            
            if folder.get('folders'):
                list_module_folders(folder, level + 1)
    
    list_module_folders(structure)
    
    md += """
---

## 📖 How to Use This Documentation

1. **Start Here:** This README provides the project overview
2. **Explore Modules:** Navigate to specific folders for detailed documentation
3. **Check Quality Metrics:** Review code quality scores and recommendations
4. **Follow Best Practices:** Address high-priority code smells

---

## 🚀 Getting Started

```bash
# Clone repository
git clone <repository-url>

# Install dependencies
# (Add your specific installation steps)

# Run application
# (Add your specific run commands)
```

---

## 🤝 Contributing

When contributing to this project:
1. Follow existing code patterns
2. Maintain quality score above 70
3. Add tests for new features
4. Update documentation

---

## 📝 Documentation Details

- **Generated By:** AI Codebase Analyzer
- **AI Engine:** Google Gemini 1.5 Flash
- **ML Analysis:** Code quality metrics and predictions
- **Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

*🤖 This documentation was automatically generated using AI-powered code analysis*
"""
    
    return md


def generate_folder_readme(folder_structure, folder_analysis):
    """Generate detailed README for a specific folder"""
    
    folder_name = folder_structure['name']
    
    md = f"""# 📁 {folder_name}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📋 Folder Overview

**Purpose:** {folder_analysis.get('purpose', 'N/A')}

**Description:** {folder_analysis.get('overview', 'N/A')}

**Organization:** {folder_analysis.get('file_organization', 'N/A')}

"""
    
    # Quality summary for folder
    if folder_analysis.get('quality_summary') and ENABLE_ML_ANALYSIS:
        md += f"**Quality:** {folder_analysis['quality_summary']}\n\n"
    
    md += """---

## 📄 File Analysis

"""
    
    # Analyze each file
    if folder_structure.get('files'):
        for file_info in folder_structure['files']:
            if 'analysis' not in file_info:
                continue
            
            analysis = file_info['analysis']
            ml_quality = analysis.get('ml_quality', {})
            
            # File header
            icon = CODE_EXTENSIONS.get(file_info['extension'], '📄')
            md += f"\n### {icon} `{file_info['name']}`\n\n"
            
            # Quality badge
            if ml_quality.get('quality_score') and ENABLE_ML_ANALYSIS:
                quality_score = ml_quality['quality_score']
                badge = generate_quality_badge(quality_score)
                md += f"{badge} **Score: {quality_score}/100**\n\n"
            
            # Purpose and functionality
            md += f"**Purpose:** {analysis.get('purpose', 'N/A')}\n\n"
            
            if analysis.get('main_functionality'):
                md += f"**Main Functionality:**\n\n{analysis['main_functionality']}\n\n"
            
            # Code flow
            if analysis.get('code_flow') and analysis['code_flow'] not in ['N/A', 'Not analyzed', 'Code flow not analyzed']:
                md += f"**Code Flow:**\n\n{analysis['code_flow']}\n\n"
            
            # Functions
            if analysis.get('functions') and len(analysis['functions']) > 0:
                md += "#### 🔧 Functions\n\n"
                for func in analysis['functions']:
                    if isinstance(func, dict):
                        md += f"**`{func.get('name', 'unknown')}`**\n\n"
                        md += f"- **Purpose:** {func.get('purpose', 'N/A')}\n"
                        if func.get('parameters'):
                            md += f"- **Parameters:** `{func.get('parameters', 'N/A')}`\n"
                        if func.get('returns'):
                            md += f"- **Returns:** `{func.get('returns', 'N/A')}`\n"
                        md += "\n"
                    else:
                        md += f"- `{func}`\n"
                md += "\n"
            
            # Classes
            if analysis.get('classes') and len(analysis['classes']) > 0:
                md += "#### 📦 Classes\n\n"
                for cls in analysis['classes']:
                    if isinstance(cls, dict):
                        md += f"**`{cls.get('name', 'unknown')}`**\n\n"
                        md += f"- **Purpose:** {cls.get('purpose', 'N/A')}\n"
                        if cls.get('methods') and len(cls.get('methods', [])) > 0:
                            md += f"- **Methods:** `{', '.join(cls.get('methods', []))}`\n"
                        md += "\n"
                    else:
                        md += f"- `{cls}`\n"
                md += "\n"
            
            # Key components
            if analysis.get('key_components') and len(analysis['key_components']) > 0:
                if analysis['key_components'] != ['Analysis unavailable']:
                    md += "**Key Components:**\n\n"
                    for comp in analysis['key_components']:
                        md += f"- {comp}\n"
                    md += "\n"
            
            # Important logic
            if analysis.get('important_logic') and len(analysis['important_logic']) > 0:
                md += "**Important Logic/Algorithms:**\n\n"
                for logic in analysis['important_logic']:
                    md += f"- {logic}\n"
                md += "\n"
            
            # Dependencies
            if analysis.get('dependencies') and len(analysis['dependencies']) > 0:
                md += f"**Dependencies:** `{', '.join(analysis['dependencies'])}`\n\n"
            
            # ML Quality Metrics
            if ml_quality.get('metrics') and ENABLE_ML_ANALYSIS:
                md += "#### 📊 Quality Metrics\n\n"
                metrics = ml_quality['metrics']
                
                md += f"- **Lines of Code:** {metrics.get('lines_of_code', 0)}\n"
                md += f"- **Cyclomatic Complexity:** {metrics.get('cyclomatic_complexity', 0):.1f}\n"
                md += f"- **Cognitive Complexity:** {metrics.get('cognitive_complexity', 0):.1f}\n"
                md += f"- **Maintainability Index:** {ml_quality.get('maintainability_index', 0):.1f}/100\n"
                md += f"- **Bug Probability:** {ml_quality.get('bug_probability', 0):.1f}%\n\n"
            
            # Code smells
            if ml_quality.get('code_smells') and len(ml_quality['code_smells']) > 0:
                md += "#### ⚠️ Code Smells\n\n"
                for smell in ml_quality['code_smells']:
                    severity = smell.get('severity', 'low').upper()
                    emoji = {'HIGH': '🔴', 'MEDIUM': '🟡', 'LOW': '🟢'}.get(severity, '⚪')
                    md += f"{emoji} **{smell.get('type')}** ({severity})\n\n"
                    md += f"- **Issue:** {smell.get('description')}\n"
                    md += f"- **Recommendation:** {smell.get('recommendation')}\n\n"
            
            # Recommendations
            if ml_quality.get('recommendations') and len(ml_quality['recommendations']) > 0:
                md += "#### 💡 Recommendations\n\n"
                for rec in ml_quality['recommendations']:
                    md += f"- {rec}\n"
                md += "\n"
            
            # Security concerns
            if analysis.get('security_concerns') and analysis['security_concerns'] != ['None identified']:
                md += "#### 🔒 Security Considerations\n\n"
                for concern in analysis['security_concerns']:
                    md += f"- {concern}\n"
                md += "\n"
            
            # Performance notes
            if analysis.get('performance_notes') and analysis['performance_notes'] != ['None identified']:
                md += "#### ⚡ Performance Notes\n\n"
                for note in analysis['performance_notes']:
                    md += f"- {note}\n"
                md += "\n"
            
            # Complexity indicator
            complexity = analysis.get('complexity', 'Unknown')
            complexity_emoji = {
                'Simple': '🟢',
                'Medium': '🟡',
                'Complex': '🔴'
            }.get(complexity, '⚪')
            md += f"**Complexity:** {complexity_emoji} {complexity}\n\n"
            
            md += "---\n\n"
    
    # Subdirectories
    if folder_structure.get('folders'):
        md += "\n## 📂 Subdirectories\n\n"
        for subfolder in folder_structure['folders']:
            file_count = len(subfolder.get('files', []))
            subfolder_count = len(subfolder.get('folders', []))
            md += f"- 📁 **{subfolder['name']}/** - {file_count} files"
            if subfolder_count > 0:
                md += f", {subfolder_count} subfolders"
            md += "\n"
        md += "\n"
    
    md += """
---

*📝 Documentation auto-generated by AI Codebase Analyzer with ML Quality Metrics*
"""
    
    return md


def save_readme(filepath, content):
    """Save README content to file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"Error saving {filepath}: {str(e)}")
        return False


def save_all_readmes(structure, all_analyses):
    """Save README.md in each folder recursively"""
    saved_files = []
    errors = []
    
    def save_for_folder(struct):
        folder_path = struct['path']
        folder_analysis = all_analyses.get(folder_path, {})
        
        # Generate README content
        readme_content = generate_folder_readme(struct, folder_analysis)
        
        # Save README.md
        readme_path = Path(folder_path) / 'README.md'
        
        if save_readme(str(readme_path), readme_content):
            saved_files.append({
                'path': str(readme_path),
                'folder': struct['name']
            })
        else:
            errors.append({
                'path': str(readme_path),
                'folder': struct['name']
            })
        
        # Process subfolders recursively
        for folder in struct.get('folders', []):
            save_for_folder(folder)
    
    save_for_folder(structure)
    return saved_files, errors


def generate_quality_report(structure):
    """Generate a separate quality report"""
    quality_stats = calculate_quality_stats(structure)
    
    if quality_stats['total_analyzed'] == 0:
        return None
    
    md = f"""# 📊 Code Quality Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## Overall Statistics

- **Files Analyzed:** {quality_stats['total_analyzed']}
- **Average Quality Score:** {quality_stats['avg_quality']:.1f}/100
- **Total Code Smells:** {quality_stats['total_smells']}

## Quality Distribution

| Rating | Count | Percentage |
|--------|-------|------------|
| 🟢 Excellent (≥85) | {quality_stats['excellent_count']} | {(quality_stats['excellent_count']/quality_stats['total_analyzed']*100):.1f}% |
| 🟡 Good (70-84) | {quality_stats['good_count']} | {(quality_stats['good_count']/quality_stats['total_analyzed']*100):.1f}% |
| 🟠 Fair (50-69) | {quality_stats['fair_count']} | {(quality_stats['fair_count']/quality_stats['total_analyzed']*100):.1f}% |
| 🔴 Poor (<50) | {quality_stats['poor_count']} | {(quality_stats['poor_count']/quality_stats['total_analyzed']*100):.1f}% |

## Files Needing Attention

"""
    
    # List files with poor quality
    def find_poor_files(struct):
        poor_files = []
        
        for file_info in struct.get('files', []):
            analysis = file_info.get('analysis', {})
            ml_quality = analysis.get('ml_quality', {})
            
            if ml_quality.get('quality_score') and ml_quality['quality_score'] < 70:
                poor_files.append({
                    'name': file_info['name'],
                    'path': file_info['path'],
                    'score': ml_quality['quality_score'],
                    'smells': len(ml_quality.get('code_smells', []))
                })
        
        for folder in struct.get('folders', []):
            poor_files.extend(find_poor_files(folder))
        
        return poor_files
    
    poor_files = find_poor_files(structure)
    poor_files.sort(key=lambda x: x['score'])
    
    if poor_files:
        md += "| File | Score | Code Smells |\n"
        md += "|------|-------|-------------|\n"
        for file in poor_files[:20]:
            md += f"| `{file['name']}` | {file['score']:.1f} | {file['smells']} |\n"
    else:
        md += "✅ All files meet quality standards!\n"
    
    md += "\n---\n\n*Generated by AI Codebase Analyzer*\n"
    
    return md