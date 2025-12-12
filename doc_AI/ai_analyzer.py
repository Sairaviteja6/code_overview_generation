"""
AI-Powered Code Analyzer with ML Integration
Combines Gemini AI analysis with ML code quality metrics
"""

import json
import google.generativeai as genai
from pathlib import Path
from config import (
    GEMINI_API_KEY, 
    GEMINI_MODEL, 
    MAX_CONTENT_CHARS,
    CODE_EXTENSIONS,
    ENABLE_ML_ANALYSIS
)
from ml_analyzer import MLCodeAnalyzer


class AICodeAnalyzer:
    """AI-powered code analyzer with ML integration"""
    
    def __init__(self):
        """Initialize AI analyzer"""
        try:
            genai.configure(api_key=GEMINI_API_KEY)
            self.model = genai.GenerativeModel(GEMINI_MODEL)
            self.ml_analyzer = MLCodeAnalyzer() if ENABLE_ML_ANALYSIS else None
            self.initialized = True
        except Exception as e:
            print(f"Error initializing AI: {str(e)}")
            self.initialized = False
    
    def analyze_file(self, filepath, content):
        """
        Analyze a single file with AI and ML
        
        Args:
            filepath: Path to the file
            content: File content
        
        Returns:
            dict: Combined AI and ML analysis results
        """
        if not self.initialized:
            return self._get_error_response("AI not initialized")
        
        if not content or content.startswith('['):
            return self._get_error_response("File could not be read")
        
        try:
            # Truncate if too long
            if len(content) > MAX_CONTENT_CHARS:
                content = content[:MAX_CONTENT_CHARS] + "\n... [Content truncated]"
            
            file_ext = Path(filepath).suffix
            file_name = Path(filepath).name
            
            # Get AI analysis
            ai_analysis = self._get_ai_analysis(file_name, file_ext, content)
            
            # Get ML quality metrics
            ml_quality = {}
            if self.ml_analyzer and ENABLE_ML_ANALYSIS:
                try:
                    ml_quality = self.ml_analyzer.analyze_code_quality(content, file_ext)
                except Exception as e:
                    ml_quality = {'error': f'ML analysis failed: {str(e)}'}
            
            # Combine results
            combined_result = {
                **ai_analysis,
                'ml_quality': ml_quality
            }
            
            return combined_result
            
        except Exception as e:
            return self._get_error_response(f"Analysis error: {str(e)}")
    
    def _get_ai_analysis(self, file_name, file_ext, content):
        """Get AI analysis from Gemini"""
        
        prompt = f"""You are an EXPERT code analyst. Analyze this code thoroughly.

**File:** {file_name}
**Type:** {file_ext}

**CODE:**
```{file_ext[1:] if file_ext else ''}
{content}
```

**Analyze and provide:**
1. **Purpose**: What this file does
2. **Main Functionality**: How it works (3-4 sentences)
3. **Functions**: List ALL functions with:
   - Exact name
   - Purpose
   - Parameters
   - Return value
4. **Classes**: List ALL classes with:
   - Name
   - Purpose
   - Methods
5. **Dependencies**: ALL imports/external libraries
6. **Code Flow**: Step-by-step execution
7. **Important Logic**: Algorithms, patterns, critical logic
8. **Complexity**: Rate as Simple/Medium/Complex
9. **Security Concerns**: Any potential security issues
10. **Performance Considerations**: Any performance concerns

**RESPOND WITH VALID JSON ONLY (no markdown):**
{{
    "purpose": "Clear one-sentence purpose",
    "main_functionality": "Detailed explanation",
    "functions": [
        {{
            "name": "function_name",
            "purpose": "What it does",
            "parameters": "Parameters with types",
            "returns": "Return type and value"
        }}
    ],
    "classes": [
        {{
            "name": "ClassName",
            "purpose": "What it does",
            "methods": ["method1", "method2"]
        }}
    ],
    "key_components": ["Variables, constants, exports"],
    "dependencies": ["import.names"],
    "complexity": "Simple|Medium|Complex",
    "code_flow": "Step-by-step explanation",
    "important_logic": ["Algorithms", "Patterns"],
    "security_concerns": ["Any security issues or 'None identified'"],
    "performance_notes": ["Performance considerations or 'None identified'"]
}}"""

        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            
            # Clean JSON
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0]
            elif '```' in text:
                text = text.split('```')[1].split('```')[0]
            
            text = text.strip()
            parsed = json.loads(text)
            
            # Ensure required fields
            required_fields = [
                'purpose', 'main_functionality', 'functions', 'classes',
                'key_components', 'dependencies', 'complexity', 'code_flow',
                'important_logic', 'security_concerns', 'performance_notes'
            ]
            
            for field in required_fields:
                if field not in parsed:
                    parsed[field] = [] if field in ['functions', 'classes', 'key_components', 
                                                     'dependencies', 'important_logic',
                                                     'security_concerns', 'performance_notes'] else 'N/A'
            
            return parsed
            
        except json.JSONDecodeError:
            return self._get_error_response("Failed to parse AI response")
        except Exception as e:
            return self._get_error_response(f"AI analysis error: {str(e)}")
    
    def analyze_folder(self, folder_name, file_summaries):
        """Analyze folder based on its files"""
        
        if not file_summaries:
            return {
                'purpose': 'Empty folder',
                'overview': 'No analyzable files',
                'file_organization': 'N/A',
                'quality_summary': 'N/A'
            }
        
        try:
            # Collect file info
            files_info = []
            quality_scores = []
            
            for f in file_summaries[:15]:
                analysis = f.get('analysis', {})
                files_info.append(f"- **{f['name']}**: {analysis.get('purpose', 'N/A')}")
                
                # Extract quality score if available
                ml_quality = analysis.get('ml_quality', {})
                if 'quality_score' in ml_quality:
                    quality_scores.append(ml_quality['quality_score'])
                
                # Add functions
                if analysis.get('functions'):
                    func_names = [fn.get('name', str(fn)) if isinstance(fn, dict) else str(fn) 
                                 for fn in analysis['functions'][:3]]
                    if func_names:
                        files_info.append(f"  Functions: {', '.join(func_names)}")
                
                # Add classes
                if analysis.get('classes'):
                    class_names = [cls.get('name', str(cls)) if isinstance(cls, dict) else str(cls) 
                                  for cls in analysis['classes'][:3]]
                    if class_names:
                        files_info.append(f"  Classes: {', '.join(class_names)}")
            
            files_text = "\n".join(files_info)
            
            # Calculate average quality
            avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
            quality_summary = f"Average Quality Score: {avg_quality:.1f}/100"
            
            prompt = f"""Analyze this folder/module based on file contents.

**Folder:** {folder_name}
**Files:** {len(file_summaries)}
**{quality_summary}**

**Files:**
{files_text}

**Respond with VALID JSON ONLY:**
{{
    "purpose": "Main role of this folder (1-2 sentences)",
    "overview": "Detailed explanation (3-4 sentences)",
    "file_organization": "How files are organized and their relationships",
    "quality_summary": "Overall code quality assessment"
}}"""

            response = self.model.generate_content(prompt)
            text = response.text.strip()
            
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0]
            elif '```' in text:
                text = text.split('```')[1].split('```')[0]
            
            return json.loads(text.strip())
            
        except Exception:
            return {
                'purpose': f'{folder_name} module',
                'overview': 'Contains multiple code files',
                'file_organization': 'Standard organization',
                'quality_summary': quality_summary if quality_scores else 'N/A'
            }
    
    def analyze_project(self, structure, total_files):
        """Generate project overview"""
        
        try:
            # Collect file types
            file_types = {}
            def collect_types(struct):
                for f in struct.get('files', []):
                    ext = f['extension']
                    ftype = CODE_EXTENSIONS.get(ext, 'Other')
                    file_types[ftype] = file_types.get(ftype, 0) + 1
                for folder in struct.get('folders', []):
                    collect_types(folder)
            
            collect_types(structure)
            folder_names = [f['name'] for f in structure.get('folders', [])]
            
            prompt = f"""Analyze this codebase structure.

**Project:** {structure['name']}
**Total Files:** {total_files}

**File Types:**
{chr(10).join([f"- {k}: {v} files" for k, v in list(file_types.items())[:10]])}

**Directories:**
{chr(10).join([f"- {name}/" for name in folder_names[:20]])}

**Respond with VALID JSON ONLY:**
{{
    "project_name": "Descriptive project name",
    "project_type": "Type (Web App, API, Library, etc.)",
    "tech_stack": ["Technologies/frameworks"],
    "architecture": "Architecture pattern (MVC, Microservices, etc.)",
    "purpose": "What this project does (2-3 sentences)",
    "key_features": ["Main features identified from structure"]
}}"""

            response = self.model.generate_content(prompt)
            text = response.text.strip()
            
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0]
            elif '```' in text:
                text = text.split('```')[1].split('```')[0]
            
            parsed = json.loads(text.strip())
            
            if not parsed.get('tech_stack'):
                parsed['tech_stack'] = list(file_types.keys())[:3]
            
            return parsed
            
        except Exception:
            return {
                'project_name': structure['name'],
                'project_type': 'Code Project',
                'tech_stack': list(file_types.keys())[:3],
                'architecture': 'Standard',
                'purpose': 'Project analysis unavailable',
                'key_features': []
            }
    
    def _get_error_response(self, error_msg):
        """Generate error response structure"""
        return {
            'purpose': error_msg,
            'main_functionality': 'N/A',
            'functions': [],
            'classes': [],
            'key_components': [],
            'dependencies': [],
            'complexity': 'Unknown',
            'code_flow': 'N/A',
            'important_logic': [],
            'security_concerns': [],
            'performance_notes': [],
            'ml_quality': {},
            'error': error_msg
        }