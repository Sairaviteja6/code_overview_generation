"""
AI Codebase Documentation Generator
Main Application with Enhanced UI and Code Suggestions
"""

import streamlit as st
import time
from pathlib import Path

# Import modules
from config import GEMINI_API_KEY, THEME, ENABLE_ML_ANALYSIS
from file_scanner import scan_directory, count_all_files, get_file_stats, read_file_content
from github_handler import validate_github_url, clone_repository, cleanup_temp_directory, extract_repo_name, get_repo_info
from ai_analyzer import AICodeAnalyzer
from readme_generator import (
    generate_main_readme, 
    save_readme, 
    save_all_readmes,
    calculate_quality_stats
)

# Page Configuration
st.set_page_config(
    page_title="AI Codebase Analyzer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# FIXED Professional CSS Styling with visible input text
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    
    .main {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 0;
    }}
    
    .block-container {{
        padding: 2rem;
        max-width: 1400px;
    }}
    
    /* FIXED: Input field text visibility */
    .stTextInput>div>div>input {{
        border-radius: 12px;
        border: 2px solid rgba(102, 126, 234, 0.3);
        padding: 0.75rem 1rem;
        font-size: 1rem;
        background: white !important;
        color: #1a1d29 !important;
        font-weight: 500;
    }}
    
    .stTextInput>div>div>input::placeholder {{
        color: #888 !important;
        opacity: 0.7;
    }}
    
    .stTextInput>div>div>input:focus {{
        border-color: {THEME['primary_color']};
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        background: white !important;
        color: #1a1d29 !important;
    }}
    
    /* Header Styles */
    .hero-header {{
        background: linear-gradient(135deg, rgba(255,255,255,0.15) 0%, rgba(255,255,255,0.05) 100%);
        backdrop-filter: blur(10px);
        padding: 3rem 2rem;
        border-radius: 24px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        border: 1px solid rgba(255,255,255,0.2);
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
    }}
    
    .hero-header h1 {{
        font-size: 3.5rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
        background: linear-gradient(to right, #fff, #f0f0f0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }}
    
    .hero-header p {{
        font-size: 1.3rem;
        opacity: 0.95;
        font-weight: 300;
        margin: 0.5rem 0;
    }}
    
    .feature-badge {{
        display: inline-block;
        background: rgba(255,255,255,0.2);
        padding: 0.5rem 1rem;
        border-radius: 20px;
        margin: 0.25rem;
        font-size: 0.9rem;
        border: 1px solid rgba(255,255,255,0.3);
    }}
    
    /* Card Styles */
    .glass-card {{
        background: rgba(255,255,255,0.95);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 20px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.8);
        margin: 1rem 0;
    }}
    
    .metric-card {{
        background: linear-gradient(135deg, {THEME['primary_color']} 0%, {THEME['secondary_color']} 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
        text-align: center;
        transition: transform 0.3s ease;
    }}
    
    .metric-card:hover {{
        transform: translateY(-5px);
        box-shadow: 0 8px 30px rgba(102, 126, 234, 0.5);
    }}
    
    .metric-value {{
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }}
    
    .metric-label {{
        font-size: 0.9rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}
    
    /* Quality Badge */
    .quality-badge {{
        display: inline-block;
        padding: 0.75rem 1.5rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 1.1rem;
        margin: 0.5rem;
    }}
    
    .quality-excellent {{
        background: linear-gradient(135deg, #00c851 0%, #007E33 100%);
        color: white;
        box-shadow: 0 4px 15px rgba(0, 200, 81, 0.3);
    }}
    
    .quality-good {{
        background: linear-gradient(135deg, #ffbb33 0%, #ff8800 100%);
        color: white;
        box-shadow: 0 4px 15px rgba(255, 187, 51, 0.3);
    }}
    
    .quality-fair {{
        background: linear-gradient(135deg, #ff8800 0%, #ff4444 100%);
        color: white;
        box-shadow: 0 4px 15px rgba(255, 136, 0, 0.3);
    }}
    
    .quality-poor {{
        background: linear-gradient(135deg, #ff4444 0%, #cc0000 100%);
        color: white;
        box-shadow: 0 4px 15px rgba(255, 68, 68, 0.3);
    }}
    
    /* Code Suggestion Card */
    .code-suggestion {{
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 100%);
        border-left: 4px solid {THEME['primary_color']};
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }}
    
    .suggestion-header {{
        font-weight: 600;
        font-size: 1.1rem;
        color: {THEME['primary_color']};
        margin-bottom: 0.5rem;
    }}
    
    .code-block {{
        background: #2d2d2d;
        color: #f8f8f2;
        padding: 1rem;
        border-radius: 8px;
        font-family: 'Courier New', monospace;
        font-size: 0.9rem;
        margin: 0.5rem 0;
        overflow-x: auto;
    }}
    
    .benefit-tag {{
        display: inline-block;
        background: rgba(0, 200, 81, 0.1);
        color: #00c851;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.85rem;
        font-weight: 600;
        margin: 0.25rem;
    }}
    
    /* Buttons */
    .stButton>button {{
        background: linear-gradient(135deg, {THEME['primary_color']} 0%, {THEME['secondary_color']} 100%);
        color: white !important;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1.1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        border: 1px solid rgba(255,255,255,0.2);
    }}
    
    .stButton>button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(102, 126, 234, 0.6);
    }}
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background: rgba(255,255,255,0.95);
        border-radius: 16px;
        padding: 0.5rem;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        border-radius: 12px;
        padding: 0.75rem 1.5rem;
        font-weight: 500;
        color: {THEME['primary_color']};
    }}
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        background: linear-gradient(135deg, {THEME['primary_color']} 0%, {THEME['secondary_color']} 100%);
        color: white;
    }}
    
    /* Progress Bar */
    .stProgress > div > div {{
        background: linear-gradient(90deg, {THEME['primary_color']} 0%, {THEME['secondary_color']} 100%);
    }}
    
    /* Radio Buttons */
    .stRadio > label {{
        background: rgba(255,255,255,0.95);
        padding: 1rem;
        border-radius: 12px;
        border: 2px solid transparent;
        transition: all 0.3s ease;
    }}
    
    .stRadio > label:hover {{
        border-color: {THEME['primary_color']};
    }}
    
    /* Code Smell Badge */
    .smell-high {{
        background: #ff4444;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }}
    
    .smell-medium {{
        background: #ffbb33;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }}
    
    .smell-low {{
        background: #00c851;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }}
    
    /* Expander styling */
    .streamlit-expanderHeader {{
        background: rgba(255,255,255,0.05);
        border-radius: 8px;
        font-weight: 600;
    }}
    </style>
""", unsafe_allow_html=True)


def render_header():
    """Render application header"""
    st.markdown("""
        <div class="hero-header">
            <h1>🤖 AI Codebase Analyzer</h1>
            <p>Intelligent Code Documentation with ML-Powered Quality Analysis</p>
            <div style="margin-top: 1.5rem;">
                <span class="feature-badge">✨ Google Gemini AI</span>
                <span class="feature-badge">📊 ML Quality Metrics</span>
                <span class="feature-badge">💡 Code Suggestions</span>
                <span class="feature-badge">🌐 GitHub Integration</span>
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_quality_overview(quality_stats):
    """Render quality statistics overview"""
    if not quality_stats or quality_stats['total_analyzed'] == 0:
        return
    
    st.markdown("## 📊 Code Quality Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Average Quality</div>
                <div class="metric-value">{quality_stats['avg_quality']:.1f}</div>
                <div style="font-size: 0.9rem;">out of 100</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Excellent Files</div>
                <div class="metric-value">{quality_stats['excellent_count']}</div>
                <div style="font-size: 0.9rem;">Score ≥ 85</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Needs Work</div>
                <div class="metric-value">{quality_stats['poor_count']}</div>
                <div style="font-size: 0.9rem;">Score < 70</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Code Smells</div>
                <div class="metric-value">{quality_stats['total_smells']}</div>
                <div style="font-size: 0.9rem;">Total detected</div>
            </div>
        """, unsafe_allow_html=True)


def render_code_suggestions(suggestions):
    """Render code improvement suggestions"""
    if not suggestions or len(suggestions) == 0:
        return
    
    st.markdown("### 💡 Code Improvement Suggestions")
    
    for idx, suggestion in enumerate(suggestions):
        with st.container():
            st.markdown(f"""
                <div class="code-suggestion">
                    <div class="suggestion-header">
                        {idx + 1}. {suggestion.get('issue', 'Code Improvement')}
                    </div>
                    <div style="margin: 0.5rem 0;">
                        <strong>Category:</strong> <span style="color: {THEME['primary_color']};">{suggestion.get('category', 'General')}</span>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**❌ Current Pattern:**")
                st.code(suggestion.get('current_pattern', 'N/A'), language='python')
            
            with col2:
                st.markdown("**✅ Suggested Pattern:**")
                st.code(suggestion.get('suggested_pattern', 'N/A'), language='python')
            
            st.markdown(f"""
                <div style="margin-top: 0.5rem;">
                    <span class="benefit-tag">{suggestion.get('benefit', 'Improvement')}</span>
                    <span style="margin-left: 1rem; color: #666; font-size: 0.9rem;">
                        <strong>Time Complexity:</strong> {suggestion.get('time_complexity', 'N/A')}
                    </span>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("---")


def render_file_analysis(file_info):
    """Render detailed file analysis with quality metrics and suggestions"""
    analysis = file_info.get('analysis', {})
    ml_quality = analysis.get('ml_quality', {})
    
    with st.expander(f"📄 {file_info['name']}", expanded=False):
        # Quality Score with visual badge
        if ml_quality.get('quality_score'):
            quality_score = ml_quality['quality_score']
            quality_rating = ml_quality.get('quality_rating', 'unknown')
            
            quality_class = f"quality-{quality_rating}"
            st.markdown(f"""
                <div class="{quality_class} quality-badge">
                    ⭐ Quality Score: {quality_score}/100 ({quality_rating.upper()})
                </div>
            """, unsafe_allow_html=True)
        
        # Purpose
        st.markdown(f"**Purpose:** {analysis.get('purpose', 'N/A')}")
        
        # Main Functionality
        if analysis.get('main_functionality'):
            st.info(analysis['main_functionality'])
        
        # Quality Metrics in columns
        if ml_quality.get('metrics'):
            st.markdown("#### 📊 Detailed Metrics")
            metrics = ml_quality['metrics']
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Lines of Code", metrics.get('lines_of_code', 0))
                st.metric("Cyclomatic Complexity", f"{metrics.get('cyclomatic_complexity', 0):.1f}")
            
            with col2:
                st.metric("Maintainability", f"{ml_quality.get('maintainability_index', 0):.1f}/100")
                st.metric("Bug Probability", f"{ml_quality.get('bug_probability', 0):.1f}%")
            
            with col3:
                st.metric("Cognitive Complexity", f"{metrics.get('cognitive_complexity', 0):.1f}")
                st.metric("Comment Ratio", f"{metrics.get('code_to_comment_ratio', 0):.2%}")
        
        # Code Suggestions - NEW FEATURE
        if ml_quality.get('code_suggestions') and len(ml_quality['code_suggestions']) > 0:
            st.markdown("---")
            render_code_suggestions(ml_quality['code_suggestions'])
        
        # Code Smells
        if ml_quality.get('code_smells'):
            st.markdown("#### ⚠️ Code Smells Detected")
            for smell in ml_quality['code_smells']:
                severity = smell.get('severity', 'low')
                st.markdown(f"""
                    <span class="smell-{severity}">{smell.get('type')}</span> - {smell.get('description')}
                """, unsafe_allow_html=True)
                st.caption(f"💡 {smell.get('recommendation')}")
        
        # Recommendations
        if ml_quality.get('recommendations'):
            st.markdown("#### 💡 General Recommendations")
            for rec in ml_quality['recommendations']:
                st.markdown(f"- {rec}")


def process_codebase(directory_path, is_github=False):
    """Process codebase with progress tracking"""
    
    # Initialize analyzer
    analyzer = AICodeAnalyzer()
    if not analyzer.initialized:
        st.error("❌ Failed to initialize AI analyzer. Check your API key in config.py")
        return None
    
    # Scan directory
    with st.spinner("📂 Scanning directory structure..."):
        structure = scan_directory(directory_path)
    
    if not structure:
        st.error("❌ Failed to scan directory")
        return None
    
    total_files = count_all_files(structure)
    
    if total_files == 0:
        st.warning("⚠️ No code files found")
        return None
    
    file_stats = get_file_stats(structure)
    
    # Display stats
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📄 Total Files", total_files)
    col2.metric("📁 Folders", file_stats['total_folders'])
    col3.metric("💾 Total Size", f"{file_stats['total_size_mb']:.2f} MB")
    col4.metric("🔤 File Types", len(file_stats['file_types']))
    
    # Analyze files
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    processed = 0
    
    def analyze_folder_files(struct):
        nonlocal processed
        
        for file_info in struct['files']:
            status_text.text(f"🔍 Analyzing: {file_info['name']}...")
            
            content = read_file_content(file_info['path'])
            analysis = analyzer.analyze_file(file_info['path'], content)
            file_info['analysis'] = analysis
            
            processed += 1
            progress_bar.progress(processed / total_files)
            time.sleep(0.05)
        
        for folder in struct['folders']:
            analyze_folder_files(folder)
    
    analyze_folder_files(structure)
    
    progress_bar.progress(1.0)
    status_text.text("✅ Analysis complete!")
    time.sleep(0.5)
    status_text.empty()
    progress_bar.empty()
    
    # Analyze folders
    with st.spinner("🔍 Analyzing folder structures..."):
        all_analyses = {}
        
        def analyze_all_folders(struct):
            if struct['files']:
                folder_analysis = analyzer.analyze_folder(struct['name'], struct['files'])
                all_analyses[struct['path']] = folder_analysis
            
            for folder in struct['folders']:
                analyze_all_folders(folder)
        
        analyze_all_folders(structure)
    
    # Project overview
    with st.spinner("🎯 Generating project overview..."):
        project_overview = analyzer.analyze_project(structure, total_files)
    
    # Calculate quality stats
    quality_stats = calculate_quality_stats(structure)
    
    # Generate documentation
    with st.spinner("📝 Generating documentation..."):
        main_readme = generate_main_readme(structure, project_overview, all_analyses, quality_stats)
        main_readme_path = Path(directory_path) / 'README.md'
        save_readme(str(main_readme_path), main_readme)
        
        saved_files, errors = save_all_readmes(structure, all_analyses)
    
    return {
        'structure': structure,
        'project_overview': project_overview,
        'all_analyses': all_analyses,
        'quality_stats': quality_stats,
        'total_files': total_files,
        'file_stats': file_stats,
        'main_readme': main_readme,
        'main_readme_path': str(main_readme_path),
        'saved_files': saved_files,
        'errors': errors
    }


def main():
    """Main application"""
    
    render_header()
    
    # Check API key
    if GEMINI_API_KEY == "YOUR_API_KEY_HERE" or not GEMINI_API_KEY:
        st.error("⚠️ **API Key Not Configured!**")
        st.info("Please update your Gemini API key in `config.py`")
        st.code("GEMINI_API_KEY = 'your-api-key-here'")
        st.markdown("Get your key from: https://aistudio.google.com/app/apikey")
        return
    
    # Input mode selection
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 📍 Choose Input Source")
    
    input_mode = st.radio(
        "Select",
        ["📂 Local Directory", "🌐 GitHub Repository"],
        horizontal=True,
        label_visibility="collapsed"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Local Directory Mode
    if input_mode == "📂 Local Directory":
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        
        col1, col2 = st.columns([4, 1])
        
        with col1:
            directory_path = st.text_input(
                "Directory Path",
                placeholder="e.g., /path/to/project or C:\\Users\\project",
                label_visibility="collapsed"
            )
        
        with col2:
            analyze_btn = st.button("🚀 Analyze", use_container_width=True)
        
        st.caption(f"💡 Current: `{Path.cwd()}`")
        st.markdown('</div>', unsafe_allow_html=True)
        
        if analyze_btn and directory_path:
            expanded_path = Path(directory_path).expanduser().resolve()
            
            if not expanded_path.exists():
                st.error(f"❌ Path does not exist: {expanded_path}")
                return
            
            if not expanded_path.is_dir():
                st.error(f"❌ Not a directory: {expanded_path}")
                return
            
            result = process_codebase(str(expanded_path), is_github=False)
            
            if result:
                st.success(f"✅ Generated {len(result['saved_files']) + 1} README files!")
                
                render_quality_overview(result['quality_stats'])
                
                # Tabs
                tab1, tab2, tab3 = st.tabs(["📁 Project", "🔍 Files & Suggestions", "📄 Docs"])
                
                with tab1:
                    po = result['project_overview']
                    st.markdown(f"## {po.get('project_name')}")
                    st.info(po.get('purpose', 'N/A'))
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Type:** {po.get('project_type')}")
                        st.markdown(f"**Architecture:** {po.get('architecture')}")
                    with col2:
                        st.markdown("**Tech Stack:**")
                        for tech in po.get('tech_stack', []):
                            st.markdown(f"- {tech}")
                
                with tab2:
                    st.markdown("### 🔍 File Analysis with Code Suggestions")
                    
                    def show_files(struct, level=0):
                        for file_info in struct.get('files', []):
                            render_file_analysis(file_info)
                        
                        for folder in struct.get('folders', []):
                            st.markdown(f"{'  ' * level}📁 **{folder['name']}/**")
                            show_files(folder, level + 1)
                    
                    show_files(result['structure'])
                
                with tab3:
                    st.markdown("### 📄 Generated Documentation")
                    st.success(f"Main: `{result['main_readme_path']}`")
                    
                    st.download_button(
                        "📥 Download Main README",
                        result['main_readme'],
                        "README.md",
                        "text/markdown",
                        use_container_width=True
                    )
                    
                    for saved in result['saved_files'][:10]:
                        st.caption(f"📁 {saved['folder']}: `{saved['path']}`")
    
    # GitHub Mode
    else:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        
        col1, col2 = st.columns([4, 1])
        
        with col1:
            github_url = st.text_input(
                "GitHub URL",
                placeholder="https://github.com/username/repository",
                label_visibility="collapsed"
            )
        
        with col2:
            clone_btn = st.button("🚀 Clone & Analyze", use_container_width=True)
        
        st.caption("💡 Public repositories only")
        st.markdown('</div>', unsafe_allow_html=True)
        
        if clone_btn and github_url:
            is_valid, error, repo_info = validate_github_url(github_url)
            
            if not is_valid:
                st.error(f"❌ {error}")
                return
            
            st.success(f"✅ Valid: **{repo_info['owner']}/{repo_info['repo']}**")
            
            try:
                temp_dir = None
                with st.spinner("📥 Cloning repository..."):
                    temp_dir = clone_repository(github_url)
                
                st.success("✅ Cloned successfully!")
                
                result = process_codebase(temp_dir, is_github=True)
                
                if result:
                    st.success(f"✅ Generated {len(result['saved_files']) + 1} README files!")
                    
                    render_quality_overview(result['quality_stats'])
                    
                    st.download_button(
                        "📥 Download Main README",
                        result['main_readme'],
                        f"{repo_info['repo']}_README.md",
                        "text/markdown",
                        use_container_width=True
                    )
                
                cleanup_temp_directory(temp_dir)
                
            except Exception as e:
                st.error(f"❌ {str(e)}")
                if temp_dir:
                    cleanup_temp_directory(temp_dir)


if __name__ == "__main__":
    main()