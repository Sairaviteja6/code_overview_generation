"""
Enhanced ML-Powered Code Quality Analyzer
Provides code quality metrics + specific code improvement suggestions
"""

import ast
import re
from typing import Dict, List, Any
import numpy as np


class MLCodeAnalyzer:
    """Machine Learning-based code quality analyzer with code suggestions"""
    
    def __init__(self):
        self.quality_thresholds = {
            'excellent': 85,
            'good': 70,
            'fair': 50,
            'poor': 30
        }
    
    def analyze_code_quality(self, code_content: str, file_extension: str) -> Dict[str, Any]:
        """
        Comprehensive ML-based code quality analysis with improvement suggestions
        """
        try:
            # Extract features
            features = self.extract_features(code_content, file_extension)
            
            # Calculate scores
            quality_score = self.predict_quality_score(features)
            maintainability_index = self.calculate_maintainability_index(features)
            bug_probability = self.predict_bug_probability(features)
            
            # Detect code smells
            code_smells = self.detect_code_smells(code_content, features)
            
            # Generate specific code suggestions
            code_suggestions = self.generate_code_suggestions(code_content, features, file_extension)
            
            # Generate recommendations
            recommendations = self.generate_recommendations(
                quality_score, 
                features, 
                code_smells
            )
            
            return {
                'quality_score': round(quality_score, 2),
                'quality_rating': self.get_quality_rating(quality_score),
                'maintainability_index': round(maintainability_index, 2),
                'bug_probability': round(bug_probability, 2),
                'code_smells': code_smells,
                'code_suggestions': code_suggestions,  # NEW
                'features': features,
                'recommendations': recommendations,
                'metrics': {
                    'lines_of_code': features['lines_of_code'],
                    'cyclomatic_complexity': features['cyclomatic_complexity'],
                    'cognitive_complexity': features['cognitive_complexity'],
                    'code_to_comment_ratio': features['comment_ratio']
                }
            }
        
        except Exception as e:
            return {
                'quality_score': 0,
                'quality_rating': 'unknown',
                'maintainability_index': 0,
                'bug_probability': 0,
                'code_smells': [],
                'code_suggestions': [],
                'recommendations': [],
                'error': str(e)
            }
    
    def generate_code_suggestions(self, code: str, features: Dict, file_ext: str) -> List[Dict[str, str]]:
        """Generate specific code improvement suggestions with before/after examples"""
        suggestions = []
        
        # 1. Loop optimization suggestions
        if file_ext == '.py':
            # Check for inefficient loops
            if 'for i in range(len(' in code:
                suggestions.append({
                    'category': 'Performance',
                    'issue': 'Inefficient loop iteration',
                    'current_pattern': 'for i in range(len(items)):\n    item = items[i]',
                    'suggested_pattern': 'for item in items:\n    # Direct iteration',
                    'benefit': '⚡ Faster execution, more Pythonic',
                    'time_complexity': 'Same O(n) but faster constant factor'
                })
            
            # String concatenation in loops
            if re.search(r'for.*:\s*\w+\s*\+=\s*[\'"]', code):
                suggestions.append({
                    'category': 'Performance',
                    'issue': 'String concatenation in loop',
                    'current_pattern': 'result = ""\nfor item in items:\n    result += str(item)',
                    'suggested_pattern': 'result = "".join(str(item) for item in items)',
                    'benefit': '⚡ O(n) instead of O(n²) time complexity',
                    'time_complexity': 'Reduced from O(n²) to O(n)'
                })
            
            # Multiple if statements that should be elif
            if_count = len(re.findall(r'\n\s*if\s+', code))
            elif_count = len(re.findall(r'\n\s*elif\s+', code))
            if if_count > 3 and elif_count == 0:
                suggestions.append({
                    'category': 'Logic',
                    'issue': 'Multiple independent if statements',
                    'current_pattern': 'if condition1:\n    action1()\nif condition2:\n    action2()',
                    'suggested_pattern': 'if condition1:\n    action1()\nelif condition2:\n    action2()',
                    'benefit': '⚡ Skip unnecessary condition checks',
                    'time_complexity': 'Better best-case performance'
                })
            
            # List comprehension opportunities
            if re.search(r'result\s*=\s*\[\]\s*\n\s*for.*:\s*\n\s*result\.append', code):
                suggestions.append({
                    'category': 'Style',
                    'issue': 'Can use list comprehension',
                    'current_pattern': 'result = []\nfor item in items:\n    result.append(transform(item))',
                    'suggested_pattern': 'result = [transform(item) for item in items]',
                    'benefit': '⚡ 30% faster, more readable',
                    'time_complexity': 'Same O(n) but optimized'
                })
            
            # Dictionary get() instead of key checking
            if re.search(r'if\s+\w+\s+in\s+\w+:', code) and 'dict' in code.lower():
                suggestions.append({
                    'category': 'Style',
                    'issue': 'Manual dictionary key checking',
                    'current_pattern': 'if key in my_dict:\n    value = my_dict[key]\nelse:\n    value = default',
                    'suggested_pattern': 'value = my_dict.get(key, default)',
                    'benefit': '📝 Cleaner, one-liner',
                    'time_complexity': 'Same O(1) lookup'
                })
        
        # 2. Complexity reduction suggestions
        if features['cyclomatic_complexity'] > 10:
            suggestions.append({
                'category': 'Complexity',
                'issue': 'High cyclomatic complexity detected',
                'current_pattern': 'Single function with many if/else branches',
                'suggested_pattern': 'Split into smaller functions or use strategy pattern',
                'benefit': '🧹 Easier to test and maintain',
                'time_complexity': 'Same complexity, better structure'
            })
        
        # 3. Deep nesting suggestions
        if features['max_nesting_depth'] > 3:
            suggestions.append({
                'category': 'Readability',
                'issue': 'Deep nesting detected',
                'current_pattern': 'if condition1:\n    if condition2:\n        if condition3:\n            action()',
                'suggested_pattern': 'if not condition1:\n    return\nif not condition2:\n    return\nif condition3:\n    action()',
                'benefit': '📖 Guard clauses improve readability',
                'time_complexity': 'Same logic, flatter structure'
            })
        
        # 4. Variable naming suggestions
        if features['naming_quality'] < 0.6:
            suggestions.append({
                'category': 'Readability',
                'issue': 'Short or unclear variable names',
                'current_pattern': 'x = calculate()\nfor i in x:\n    process(i)',
                'suggested_pattern': 'results = calculate()\nfor result in results:\n    process(result)',
                'benefit': '📖 Self-documenting code',
                'time_complexity': 'No performance impact'
            })
        
        # 5. Long function suggestions
        if features['avg_function_length'] > 50:
            suggestions.append({
                'category': 'Structure',
                'issue': 'Functions are too long',
                'current_pattern': 'def process_data():\n    # 100+ lines of code',
                'suggested_pattern': 'def process_data():\n    data = load_data()\n    cleaned = clean_data(data)\n    return transform_data(cleaned)',
                'benefit': '🧩 Single Responsibility Principle',
                'time_complexity': 'Same performance, better modularity'
            })
        
        # 6. Exception handling suggestions
        if 'try:' in code and 'except:' in code:
            if re.search(r'except\s*:', code):
                suggestions.append({
                    'category': 'Best Practices',
                    'issue': 'Bare except clause',
                    'current_pattern': 'try:\n    risky_operation()\nexcept:\n    pass',
                    'suggested_pattern': 'try:\n    risky_operation()\nexcept SpecificException as e:\n    handle_error(e)',
                    'benefit': '🐛 Better error handling',
                    'time_complexity': 'Negligible overhead'
                })
        
        # 7. Global variable usage
        if re.search(r'\nglobal\s+\w+', code):
            suggestions.append({
                'category': 'Best Practices',
                'issue': 'Global variables detected',
                'current_pattern': 'global counter\ncounter += 1',
                'suggested_pattern': 'def increment(counter):\n    return counter + 1',
                'benefit': '🔒 Better encapsulation and testability',
                'time_complexity': 'No performance impact'
            })
        
        # 8. Mutable default arguments
        if re.search(r'def\s+\w+\([^)]*=\s*\[\]', code) or re.search(r'def\s+\w+\([^)]*=\s*\{\}', code):
            suggestions.append({
                'category': 'Bug Prevention',
                'issue': 'Mutable default argument',
                'current_pattern': 'def add_item(item, items=[]):\n    items.append(item)\n    return items',
                'suggested_pattern': 'def add_item(item, items=None):\n    if items is None:\n        items = []\n    items.append(item)\n    return items',
                'benefit': '🐛 Prevents unexpected behavior',
                'time_complexity': 'Negligible overhead'
            })
        
        return suggestions
    
    def extract_features(self, code_content: str, file_extension: str) -> Dict[str, float]:
        """Extract numerical features from code"""
        
        lines = code_content.split('\n')
        
        # Basic metrics
        lines_of_code = len([l for l in lines if l.strip() and not l.strip().startswith('#')])
        total_lines = len(lines)
        blank_lines = len([l for l in lines if not l.strip()])
        comment_lines = len([l for l in lines if l.strip().startswith('#') or l.strip().startswith('//')])
        
        # Calculate ratios
        comment_ratio = comment_lines / total_lines if total_lines > 0 else 0
        blank_ratio = blank_lines / total_lines if total_lines > 0 else 0
        
        # Function and class counts
        function_count = self.count_functions(code_content, file_extension)
        class_count = self.count_classes(code_content, file_extension)
        
        # Complexity metrics
        cyclomatic_complexity = self.calculate_cyclomatic_complexity(code_content, file_extension)
        cognitive_complexity = self.calculate_cognitive_complexity(code_content)
        
        # Code patterns
        nesting_depth = self.calculate_max_nesting_depth(code_content)
        long_functions = self.count_long_functions(code_content, file_extension)
        
        # Naming quality
        naming_score = self.evaluate_naming_quality(code_content)
        
        # Duplication estimation
        duplication_score = self.estimate_duplication(code_content)
        
        return {
            'lines_of_code': lines_of_code,
            'total_lines': total_lines,
            'comment_ratio': comment_ratio,
            'blank_ratio': blank_ratio,
            'function_count': function_count,
            'class_count': class_count,
            'cyclomatic_complexity': cyclomatic_complexity,
            'cognitive_complexity': cognitive_complexity,
            'max_nesting_depth': nesting_depth,
            'long_functions_count': long_functions,
            'naming_quality': naming_score,
            'duplication_score': duplication_score,
            'avg_function_length': lines_of_code / function_count if function_count > 0 else 0
        }
    
    def predict_quality_score(self, features: Dict[str, float]) -> float:
        """Predict overall code quality score (0-100)"""
        
        weights = {
            'complexity': 0.25,
            'maintainability': 0.25,
            'readability': 0.20,
            'structure': 0.15,
            'documentation': 0.15
        }
        
        # Complexity score (inverse - lower is better)
        complexity_score = 100 - min(100, (
            features['cyclomatic_complexity'] * 2 +
            features['cognitive_complexity'] * 1.5 +
            features['max_nesting_depth'] * 5
        ))
        
        # Maintainability score
        maintainability_score = 100 - (
            features['long_functions_count'] * 10 +
            features['duplication_score'] * 20
        )
        maintainability_score = max(0, maintainability_score)
        
        # Readability score
        readability_score = (
            features['naming_quality'] * 50 +
            min(features['comment_ratio'] * 200, 30) +
            (100 - features['blank_ratio'] * 50)
        )
        readability_score = min(100, readability_score)
        
        # Structure score
        structure_score = 100
        if features['function_count'] > 0:
            if features['avg_function_length'] > 50:
                structure_score -= 20
            if features['class_count'] == 0 and features['function_count'] > 10:
                structure_score -= 10
        
        # Documentation score
        documentation_score = min(100, features['comment_ratio'] * 300)
        
        # Weighted final score
        final_score = (
            complexity_score * weights['complexity'] +
            maintainability_score * weights['maintainability'] +
            readability_score * weights['readability'] +
            structure_score * weights['structure'] +
            documentation_score * weights['documentation']
        )
        
        return max(0, min(100, final_score))
    
    def calculate_maintainability_index(self, features: Dict[str, float]) -> float:
        """Calculate maintainability index (0-100)"""
        
        loc = features['lines_of_code']
        cyclomatic = features['cyclomatic_complexity']
        comment_ratio = features['comment_ratio']
        
        if loc == 0:
            return 100
        
        # Halstead Volume approximation
        volume = loc * 4.5
        
        # Maintainability Index formula (simplified)
        mi = 171 - 5.2 * np.log(volume) - 0.23 * cyclomatic - 16.2 * np.log(loc)
        mi = mi + 50 * np.sin(np.sqrt(2.4 * comment_ratio * 100))
        
        # Normalize to 0-100
        mi = max(0, min(100, (mi / 171) * 100))
        
        return mi
    
    def predict_bug_probability(self, features: Dict[str, float]) -> float:
        """Predict probability of bugs (0-100)"""
        
        # Risk factors
        complexity_risk = min(100, features['cyclomatic_complexity'] * 3)
        size_risk = min(100, features['lines_of_code'] / 10)
        structure_risk = features['long_functions_count'] * 15
        nesting_risk = features['max_nesting_depth'] * 12
        duplication_risk = features['duplication_score'] * 30
        doc_risk = (1 - features['comment_ratio']) * 20
        
        # Combined risk
        total_risk = (
            complexity_risk * 0.25 +
            size_risk * 0.15 +
            structure_risk * 0.20 +
            nesting_risk * 0.15 +
            duplication_risk * 0.15 +
            doc_risk * 0.10
        )
        
        return min(100, total_risk)
    
    def detect_code_smells(self, code_content: str, features: Dict[str, float]) -> List[Dict[str, str]]:
        """Detect common code smells"""
        smells = []
        
        if features['avg_function_length'] > 50:
            smells.append({
                'type': 'Long Method',
                'severity': 'medium',
                'description': 'Functions are too long. Consider breaking them down.',
                'recommendation': 'Split functions into smaller units (max 50 lines)'
            })
        
        if features['cyclomatic_complexity'] > 15:
            smells.append({
                'type': 'High Complexity',
                'severity': 'high',
                'description': 'Code has high cyclomatic complexity.',
                'recommendation': 'Simplify conditional logic and reduce branching'
            })
        
        if features['max_nesting_depth'] > 4:
            smells.append({
                'type': 'Deep Nesting',
                'severity': 'high',
                'description': 'Code has deeply nested structures.',
                'recommendation': 'Extract nested logic into separate functions'
            })
        
        if features['comment_ratio'] < 0.05:
            smells.append({
                'type': 'Lack of Documentation',
                'severity': 'medium',
                'description': 'Insufficient code comments and documentation.',
                'recommendation': 'Add docstrings and comments for complex logic'
            })
        
        if features['duplication_score'] > 0.3:
            smells.append({
                'type': 'Code Duplication',
                'severity': 'medium',
                'description': 'Potential code duplication detected.',
                'recommendation': 'Extract common code into reusable functions'
            })
        
        if features['function_count'] > 20 and features['class_count'] <= 1:
            smells.append({
                'type': 'God Class/Module',
                'severity': 'high',
                'description': 'Too many functions in a single file.',
                'recommendation': 'Split into multiple modules'
            })
        
        return smells
    
    def generate_recommendations(self, quality_score: float, features: Dict, 
                                 code_smells: List[Dict]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if quality_score < 50:
            recommendations.append("🔴 URGENT: Major refactoring needed")
        elif quality_score < 70:
            recommendations.append("🟡 Consider refactoring to improve maintainability")
        elif quality_score >= 85:
            recommendations.append("🟢 Excellent code quality!")
        
        if features['cyclomatic_complexity'] > 10:
            recommendations.append("Reduce complexity: Break down complex functions")
        
        if features['comment_ratio'] < 0.1:
            recommendations.append("Add more documentation")
        
        if features['long_functions_count'] > 3:
            recommendations.append("Shorten long functions")
        
        if features['max_nesting_depth'] > 3:
            recommendations.append("Reduce nesting depth")
        
        for smell in code_smells:
            if smell['severity'] == 'high':
                recommendations.append(f"⚠️ {smell['type']}: {smell['recommendation']}")
        
        return recommendations[:5]
    
    def get_quality_rating(self, score: float) -> str:
        """Convert quality score to rating"""
        if score >= self.quality_thresholds['excellent']:
            return 'excellent'
        elif score >= self.quality_thresholds['good']:
            return 'good'
        elif score >= self.quality_thresholds['fair']:
            return 'fair'
        elif score >= self.quality_thresholds['poor']:
            return 'poor'
        else:
            return 'critical'
    
    # Helper methods (unchanged from original)
    
    def count_functions(self, code: str, ext: str) -> int:
        if ext == '.py':
            try:
                tree = ast.parse(code)
                return len([n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)])
            except:
                pass
        patterns = [r'\bdef\s+\w+', r'\bfunction\s+\w+', r'\w+\s*\([^)]*\)\s*{']
        count = 0
        for pattern in patterns:
            count += len(re.findall(pattern, code))
        return count
    
    def count_classes(self, code: str, ext: str) -> int:
        if ext == '.py':
            try:
                tree = ast.parse(code)
                return len([n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)])
            except:
                pass
        return len(re.findall(r'\bclass\s+\w+', code))
    
    def calculate_cyclomatic_complexity(self, code: str, ext: str) -> float:
        decision_keywords = ['if', 'elif', 'else', 'for', 'while', 'case', 
                           'catch', 'and', 'or', '&&', '||', '?']
        complexity = 1
        for keyword in decision_keywords:
            complexity += len(re.findall(r'\b' + keyword + r'\b', code))
        func_count = max(1, self.count_functions(code, ext))
        return complexity / func_count
    
    def calculate_cognitive_complexity(self, code: str) -> float:
        nesting = self.calculate_max_nesting_depth(code)
        decision_count = len(re.findall(r'\b(if|for|while|switch|catch)\b', code))
        return (nesting * 2) + decision_count
    
    def calculate_max_nesting_depth(self, code: str) -> int:
        max_depth = 0
        current_depth = 0
        
        for line in code.split('\n'):
            stripped = line.strip()
            if any(kw in stripped for kw in ['if', 'for', 'while', 'def', 'class', '{']):
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            if '}' in stripped:
                current_depth = max(0, current_depth - 1)
        
        return max_depth
    
    def count_long_functions(self, code: str, ext: str) -> int:
        if ext != '.py':
            return 0
        try:
            tree = ast.parse(code)
            long_funcs = 0
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_lines = node.end_lineno - node.lineno
                    if func_lines > 50:
                        long_funcs += 1
            return long_funcs
        except:
            return 0
    
    def evaluate_naming_quality(self, code: str) -> float:
        identifiers = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', code)
        if not identifiers:
            return 0.5
        descriptive_count = len([i for i in identifiers if len(i) > 3])
        snake_case_count = len([i for i in identifiers if '_' in i or i.islower()])
        score = (descriptive_count / len(identifiers)) * 0.6 + \
                (snake_case_count / len(identifiers)) * 0.4
        return min(1.0, score)
    
    def estimate_duplication(self, code: str) -> float:
        lines = [l.strip() for l in code.split('\n') if l.strip() and not l.strip().startswith('#')]
        if len(lines) < 10:
            return 0.0
        line_counts = {}
        for line in lines:
            if len(line) > 20:
                line_counts[line] = line_counts.get(line, 0) + 1
        duplicates = sum(1 for count in line_counts.values() if count > 1)
        duplication_ratio = duplicates / len(lines)
        return min(1.0, duplication_ratio)