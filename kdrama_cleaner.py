import streamlit as st
import pandas as pd
import requests
from datetime import datetime, timedelta
from requests.adapters import HTTPAdapter, Retry
import time
import logging
from typing import Dict, List, Optional, Tuple
import json
from dataclasses import dataclass
from functools import wraps
import asyncio
import hashlib

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION & SETUP
# ═══════════════════════════════════════════════════════════════════════════════

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
@dataclass
class AppConfig:
    TMDB_API_KEY: str = "1ed561fb37e519f53ad157c9d47498b8"
    BASE_URL: str = "https://api.themoviedb.org/3"
    IMAGE_BASE_URL: str = "https://image.tmdb.org/t/p/w500"
    CACHE_TTL: int = 3600  # 1 hour
    MAX_RETRIES: int = 3
    TIMEOUT: int = 15
    PAGE_SIZE: int = 20
    MAX_PAGES_PER_YEAR: int = 3
    MAX_SEARCH_PAGES: int = 5

config = AppConfig()

# Page configuration
st.set_page_config(
    page_title="K-Drama Hub Pro",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/your-repo/kdrama-hub',
        'Report a bug': 'https://github.com/your-repo/kdrama-hub/issues',
        'About': "# K-Drama Hub Pro\nDiscover the best Korean dramas with advanced search & filtering!"
    }
)

# ═══════════════════════════════════════════════════════════════════════════════
# ENHANCED STYLES
# ═══════════════════════════════════════════════════════════════════════════════

def load_custom_css():
    """Load enhanced production-ready CSS with modern design trends."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    /* CSS Variables for Theme Management */
    :root {
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --accent-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        --background-primary: #0a0a0f;
        --background-secondary: #1a1a2e;
        --background-tertiary: #16213e;
        --surface-primary: #1e1e2e;
        --surface-secondary: #2d2d44;
        --surface-hover: #3a3a58;
        --text-primary: #ffffff;
        --text-secondary: rgba(255,255,255,0.8);
        --text-muted: rgba(255,255,255,0.6);
        --border-color: rgba(255,255,255,0.1);
        --shadow-primary: 0 8px 32px rgba(0,0,0,0.3);
        --shadow-hover: 0 20px 40px rgba(102, 126, 234, 0.2);
        --border-radius: 16px;
        --border-radius-large: 24px;
        --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    /* Global Styles */
    .stApp {
        background: linear-gradient(135deg, var(--background-primary) 0%, var(--background-secondary) 50%, var(--background-tertiary) 100%);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary);
    }
    
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    /* Enhanced Header */
    .hero-header {
        text-align: center;
        padding: 3rem 2rem;
        margin-bottom: 2rem;
        background: var(--primary-gradient);
        border-radius: var(--border-radius-large);
        box-shadow: var(--shadow-primary);
        position: relative;
        overflow: hidden;
    }
    
    .hero-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: 
            radial-gradient(circle at 20% 20%, rgba(255,255,255,0.1) 0%, transparent 50%),
            radial-gradient(circle at 80% 80%, rgba(255,255,255,0.05) 0%, transparent 50%),
            radial-gradient(circle at 40% 60%, rgba(255,255,255,0.03) 0%, transparent 50%);
        pointer-events: none;
    }
    
    .hero-title {
        font-size: clamp(2.5rem, 5vw, 4rem);
        font-weight: 800;
        color: white;
        margin: 0;
        text-shadow: 2px 2px 8px rgba(0,0,0,0.3);
        position: relative;
        z-index: 1;
        background: linear-gradient(45deg, #ffffff, #f0f0f0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .hero-subtitle {
        font-size: 1.25rem;
        color: rgba(255,255,255,0.9);
        margin-top: 1rem;
        font-weight: 400;
        position: relative;
        z-index: 1;
    }
    
    .hero-stats {
        display: flex;
        justify-content: center;
        gap: 2rem;
        margin-top: 2rem;
        flex-wrap: wrap;
        position: relative;
        z-index: 1;
    }
    
    .hero-stat {
        background: rgba(255,255,255,0.15);
        backdrop-filter: blur(10px);
        border-radius: var(--border-radius);
        padding: 1rem 1.5rem;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    .hero-stat-number {
        font-size: 1.5rem;
        font-weight: 700;
        color: white;
        margin: 0;
    }
    
    .hero-stat-label {
        font-size: 0.9rem;
        color: rgba(255,255,255,0.8);
        margin-top: 0.25rem;
    }
    
    /* Enhanced Search Section */
    .search-section {
        background: var(--surface-primary);
        border-radius: var(--border-radius-large);
        padding: 2rem;
        margin: 2rem 0;
        border: 1px solid var(--border-color);
        box-shadow: var(--shadow-primary);
        backdrop-filter: blur(20px);
    }
    
    .search-header {
        color: var(--text-primary);
        font-size: 1.5rem;
        font-weight: 600;
        margin-bottom: 1.5rem;
        text-align: center;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
    }
    
    .filter-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        gap: 1.5rem;
        margin-top: 1.5rem;
    }
    
    .filter-card {
        background: var(--surface-secondary);
        border-radius: var(--border-radius);
        padding: 0.3rem;
        border: 1px solid var(--border-color);
        transition: var(--transition);
        margin-bottom: 1rem;
    }
    
    .filter-card:hover {
        background: var(--surface-hover);
        border-color: rgba(102, 126, 234, 0.3);
        transform: translateY(-2px);
    }
    
    .filter-title {
        color: var(--text-primary);
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        padding-top: 15px;
    }
    
    /* Enhanced Drama Cards */
    .results-header {
        background: var(--surface-primary);
        border-radius: var(--border-radius);
        padding: 1.5rem;
        margin: 2rem 0 1rem 0;
        border: 1px solid var(--border-color);
        text-align: center;
    }
    
    .results-stats {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 1rem;
        margin: 2rem 0;
    }
    
    .stat-card {
        background: var(--surface-primary);
        border-radius: var(--border-radius);
        padding: 1.5rem;
        text-align: center;
        border: 1px solid var(--border-color);
        transition: var(--transition);
        cursor: pointer;
    }
    
    .stat-card:hover {
        transform: translateY(-4px);
        box-shadow: var(--shadow-hover);
        border-color: rgba(102, 126, 234, 0.4);
    }
    
    .stat-number {
        font-size: 2rem;
        font-weight: 700;
        background: var(--primary-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0;
    }
    
    .stat-label {
        font-size: 0.9rem;
        color: var(--text-muted);
        margin-top: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .drama-card {
        background: var(--surface-primary);
        border-radius: var(--border-radius-large);
        padding: 0;
        margin-bottom: 2rem;
        box-shadow: var(--shadow-primary);
        transition: var(--transition);
        border: 1px solid var(--border-color);
        overflow: hidden;
        position: relative;
        height: auto;
        min-height: 700px;
        display: flex;
        flex-direction: column;
    }
    
    .drama-card:hover {
        transform: translateY(-8px) scale(1.01);
        box-shadow: var(--shadow-hover);
        border-color: rgba(102, 126, 234, 0.4);
    }
    
    .drama-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--primary-gradient);
        opacity: 0;
        transition: var(--transition);
        z-index: 1;
    }
    
    .drama-card:hover::before {
        opacity: 1;
    }
    
    .card-image-container {
        position: relative;
        overflow: hidden;
        height: 400px;
        background: var(--surface-secondary);
    }
    
    .card-image {
        width: 100%;
        height: 100%;
        object-fit: cover;
        transition: var(--transition);
    }
    
    .drama-card:hover .card-image {
        transform: scale(1.05);
    }
    
    .rank-badge {
        position: absolute;
        top: 1rem;
        left: 1rem;
        background: var(--secondary-gradient);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.9rem;
        z-index: 2;
        box-shadow: 0 4px 12px rgba(240, 147, 251, 0.4);
        backdrop-filter: blur(10px);
    }
    
    .quality-badge {
        position: absolute;
        top: 1rem;
        right: 1rem;
        background: rgba(0,0,0,0.7);
        color: white;
        padding: 0.4rem 0.8rem;
        border-radius: 15px;
        font-weight: 600;
        font-size: 0.8rem;
        z-index: 2;
        backdrop-filter: blur(10px);
    }
    
    .card-content {
        padding: 1.5rem;
        color: var(--text-primary);
        display: flex;
        flex-direction: column;
        flex: 1;
    }
    
    .drama-title {
        font-size: 1.4rem;
        font-weight: 600;
        color: var(--text-primary);
        margin: 0 0 1rem 0;
        line-height: 1.3;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }
    
    .drama-meta {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 1rem;
        flex-wrap: wrap;
    }
    
    .rating-badge {
        background: var(--accent-gradient);
        color: white;
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.9rem;
        display: flex;
        align-items: center;
        gap: 0.3rem;
    }
    
    .date-badge {
        background: rgba(255,255,255,0.1);
        color: var(--text-secondary);
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.1);
    }
    
    .genre-container {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin: 1rem 0;
    }
    
    .genre-tag {
        background: var(--secondary-gradient);
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-size: 0.8rem;
        font-weight: 500;
        transition: var(--transition);
        cursor: pointer;
    }
    
    .genre-tag:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 12px rgba(240, 147, 251, 0.4);
    }
    
    .drama-description {
        font-size: 0.9rem;
        color: var(--text-secondary);
        line-height: 1.5;
        margin: 0.8rem 0;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden;
        flex-grow: 1;
    }
    
    .votes-info {
        background: rgba(255,255,255,0.05);
        color: var(--text-muted);
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-size: 0.8rem;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.05);
    }
    
    .action-buttons {
        display: flex;
        gap: 0.8rem;
        margin-top: auto;
        padding-top: 1rem;
    }
    
    .btn-primary {
        background: var(--primary-gradient);
        color: white;
        border: none;
        padding: 0.8rem 1.2rem;
        border-radius: 25px;
        font-weight: 600;
        text-decoration: none;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        transition: var(--transition);
        font-size: 0.85rem;
        flex: 1;
        min-width: 120px;
        cursor: pointer;
    }
    
    .btn-primary:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
        text-decoration: none;
        color: white;
    }
    
    .btn-secondary {
        background: rgba(255,255,255,0.1);
        color: var(--text-primary);
        border: 1px solid rgba(255,255,255,0.2);
        padding: 0.8rem 1.2rem;
        border-radius: 25px;
        font-weight: 500;
        text-decoration: none;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        transition: var(--transition);
        font-size: 0.85rem;
        flex: 1;
        cursor: pointer;
        min-width: 120px;
    }
    
    .btn-secondary:hover {
        background: rgba(255,255,255,0.15);
        border-color: rgba(255,255,255,0.3);
        transform: translateY(-2px);
        text-decoration: none;
        color: var(--text-primary);
    }
    
    .btn-disabled {
        background: rgba(255,255,255,0.05);
        color: var(--text-muted);
        padding: 0.8rem 1.2rem;
        border-radius: 25px;
        font-weight: 500;
        font-size: 0.85rem;
        text-align: center;
        flex: 1;
        min-width: 120px;
        border: 1px solid rgba(255,255,255,0.1);
        cursor: not-allowed;
    }
    
    /* Loading States */
    .loading-container {
        text-align: center;
        padding: 3rem;
        background: var(--surface-primary);
        border-radius: var(--border-radius-large);
        margin: 2rem 0;
        border: 1px solid var(--border-color);
    }
    
    .loading-spinner {
        border: 4px solid rgba(102, 126, 234, 0.2);
        border-top: 4px solid #667eea;
        border-radius: 50%;
        width: 50px;
        height: 50px;
        animation: spin 1s linear infinite;
        margin: 0 auto 1rem;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Error States */
    .error-container {
        background: linear-gradient(135deg, #ff6b6b, #ee5a24);
        color: white;
        padding: 1.5rem;
        border-radius: var(--border-radius);
        margin: 1rem 0;
        text-align: center;
    }
    
    .warning-container {
        background: linear-gradient(135deg, #feca57, #ff9ff3);
        color: #333;
        padding: 1.5rem;
        border-radius: var(--border-radius);
        margin: 1rem 0;
        text-align: center;
    }
    
    /* No Results */
    .no-results {
        text-align: center;
        padding: 4rem 2rem;
        color: var(--text-secondary);
        background: var(--surface-primary);
        border-radius: var(--border-radius-large);
        border: 1px solid var(--border-color);
        margin: 2rem 0;
    }
    
    .no-results h2 {
        color: var(--text-primary);
        margin-bottom: 1rem;
        font-size: 2rem;
    }
    
    .no-results-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
        opacity: 0.5;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .hero-title {
            font-size: 2.5rem;
        }
        
        .filter-grid {
            grid-template-columns: 1fr;
        }
        
        .drama-meta {
            flex-direction: column;
            align-items: flex-start;
            gap: 0.5rem;
        }
        
        .results-stats {
            grid-template-columns: repeat(2, 1fr);
        }
        
        .action-buttons {
            flex-direction: column;
        }
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--background-secondary);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--primary-gradient);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--secondary-gradient);
    }
    </style>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS & ERROR HANDLING
# ═══════════════════════════════════════════════════════════════════════════════

def handle_errors(func):
    """Decorator for consistent error handling."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error in {func.__name__}: {str(e)}")
            st.error("🔌 Network error. Please check your connection and try again.")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in {func.__name__}: {str(e)}")
            st.error(f"⚠️ An unexpected error occurred: {str(e)}")
            return None
    return wrapper

def create_cache_key(*args) -> str:
    """Create a consistent cache key from arguments."""
    key_string = "_".join(str(arg) for arg in args)
    return hashlib.md5(key_string.encode()).hexdigest()

# ═══════════════════════════════════════════════════════════════════════════════
# API CLIENT CLASS
# ═══════════════════════════════════════════════════════════════════════════════

class TMDbClient:
    """Enhanced TMDb API client with better error handling and caching."""
    
    def __init__(self):
        self.session = self._create_session()
        self.base_url = config.BASE_URL
        self.api_key = config.TMDB_API_KEY
        
    def _create_session(self) -> requests.Session:
        """Create a requests session with retry strategy."""
        session = requests.Session()
        retries = Retry(
            total=config.MAX_RETRIES,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            respect_retry_after_header=True
        )
        session.mount("https://", HTTPAdapter(max_retries=retries))
        return session
    
    @handle_errors
    def _make_request(self, endpoint: str, params: Dict) -> Optional[Dict]:
        """Make a request to the TMDb API."""
        url = f"{self.base_url}/{endpoint}"
        params.update({"api_key": self.api_key, "language": "en-US"})
        
        response = self.session.get(url, params=params, timeout=config.TIMEOUT)
        response.raise_for_status()
        return response.json()
    
    @st.cache_data(ttl=config.CACHE_TTL, show_spinner=False)
    def get_genres(_self) -> Dict[int, str]:
        """Fetch TV show genres."""
        data = _self._make_request("genre/tv/list", {})
        if data and "genres" in data:
            return {g["id"]: g["name"] for g in data["genres"]}
        return {}
    
    @st.cache_data(ttl=config.CACHE_TTL, show_spinner=False)
    def get_trailer(_self, tv_id: int) -> Optional[str]:
        """Get YouTube trailer URL for a TV show."""
        data = _self._make_request(f"tv/{tv_id}/videos", {})
        if data and "results" in data:
            for video in data["results"]:
                if video.get("site") == "YouTube" and video.get("type") == "Trailer":
                    return f"https://www.youtube.com/watch?v={video['key']}"
        return None
    
    @st.cache_data(ttl=1800, show_spinner=False)  # 30 minutes cache
    def search_dramas(_self, query: str) -> List[Dict]:
        """Search for Korean dramas."""
        all_results = []
        
        for page in range(1, config.MAX_SEARCH_PAGES + 1):
            data = _self._make_request("search/tv", {
                "query": query,
                "page": page,
                "include_adult": False
            })
            
            if data and "results" in data:
                # Filter for Korean content
                korean_results = [
                    result for result in data["results"] 
                    if result.get("original_language") == "ko"
                ]
                all_results.extend(korean_results)
            else:
                break
                
            time.sleep(0.1)  # Rate limiting
        
        return all_results
    
    @st.cache_data(ttl=config.CACHE_TTL, show_spinner=False)
    def discover_dramas(_self, start_year: int, end_year: int) -> List[Dict]:
        """Discover Korean dramas by year range."""
        all_results = []
        
        for year in range(start_year, end_year + 1):
            for page in range(1, config.MAX_PAGES_PER_YEAR + 1):
                data = _self._make_request("discover/tv", {
                    "sort_by": "vote_average.desc",
                    "first_air_date.gte": f"{year}-01-01",
                    "first_air_date.lte": f"{year}-12-31",
                    "with_original_language": "ko",
                    "vote_count.gte": 10,
                    "page": page
                })
                
                if data and "results" in data:
                    all_results.extend(data["results"])
                else:
                    break
                    
                time.sleep(0.1)  # Rate limiting
        
        return all_results

# ═══════════════════════════════════════════════════════════════════════════════
# DATA PROCESSING
# ═══════════════════════════════════════════════════════════════════════════════

class DramaProcessor:
    """Process and filter drama data."""
    
    def __init__(self, genre_map: Dict[int, str]):
        self.genre_map = genre_map
    
    def process_raw_data(self, raw_data: List[Dict]) -> pd.DataFrame:
        """Convert raw API data to processed DataFrame."""
        if not raw_data:
            return pd.DataFrame()
        
        df = pd.DataFrame(raw_data)
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['id'])
        
        # Select required columns
        required_cols = ['id', 'name', 'overview', 'first_air_date', 'vote_average', 
                        'vote_count', 'poster_path', 'genre_ids', 'popularity']
        available_cols = [col for col in required_cols if col in df.columns]
        df = df[available_cols]
        
        # Rename columns
        column_mapping = {
            'id': 'ID',
            'name': 'Name',
            'overview': 'Overview',
            'first_air_date': 'Aired Date',
            'vote_average': 'Score',
            'vote_count': 'Votes',
            'poster_path': 'Poster',
            'genre_ids': 'Genres',
            'popularity': 'Popularity'
        }
        df = df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns})
        
        # Process data types
        df['Aired Date'] = pd.to_datetime(df['Aired Date'], errors='coerce')
        df['Poster URL'] = df['Poster'].apply(
            lambda x: config.IMAGE_BASE_URL + x if pd.notna(x) and x else ''
        )
        df['Genre Names'] = df['Genres'].apply(self._process_genres)
        
        # Add quality indicators
        df['Quality Score'] = self._calculate_quality_score(df)
        
        # Clean data
        df = df.dropna(subset=['Name', 'Aired Date'])
        df = df[df['Score'] > 0]
        
        return df.reset_index(drop=True)
    
    def _process_genres(self, genre_ids) -> List[str]:
        """Convert genre IDs to names."""
        if not isinstance(genre_ids, list):
            return []
        return [self.genre_map.get(gid, "") for gid in genre_ids if self.genre_map.get(gid, "")]
    
    def _calculate_quality_score(self, df: pd.DataFrame) -> pd.Series:
        """Calculate a quality score based on multiple factors."""
        # Normalize scores
        norm_rating = df['Score'] / 10.0
        norm_votes = (df['Votes'] - df['Votes'].min()) / (df['Votes'].max() - df['Votes'].min())
        norm_popularity = (df['Popularity'] - df['Popularity'].min()) / (df['Popularity'].max() - df['Popularity'].min())
        
        # Weighted quality score
        quality_score = (norm_rating * 0.5) + (norm_votes * 0.3) + (norm_popularity * 0.2)
        return quality_score * 100
    
    def filter_dramas(self, df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
        """Apply filters to drama DataFrame."""
        if df.empty:
            return df
        
        filtered_df = df.copy()
        
        # Text search
        if filters.get('search_term'):
            search_mask = (
                filtered_df['Name'].str.contains(filters['search_term'], case=False, na=False) |
                filtered_df['Overview'].str.contains(filters['search_term'], case=False, na=False)
            )
            filtered_df = filtered_df[search_mask]
        
        # Genre filter
        if filters.get('genres'):
            genre_mask = filtered_df['Genre Names'].apply(
                lambda genres: any(genre in filters['genres'] for genre in genres)
            )
            filtered_df = filtered_df[genre_mask]
        
        # Rating filter
        if 'min_rating' in filters and 'max_rating' in filters:
            filtered_df = filtered_df[
                (filtered_df['Score'] >= filters['min_rating']) & 
                (filtered_df['Score'] <= filters['max_rating'])
            ]
        
        # Year filter
        if 'start_year' in filters and 'end_year' in filters:
            filtered_df = filtered_df[
                (filtered_df['Aired Date'].dt.year >= filters['start_year']) & 
                (filtered_df['Aired Date'].dt.year <= filters['end_year'])
            ]
        
        # Sort results
        sort_mapping = {
            "Rating (High to Low)": ('Score', False),
            "Rating (Low to High)": ('Score', True),
            "Release Date (Newest)": ('Aired Date', False),
            "Release Date (Oldest)": ('Aired Date', True),
            "Popularity": ('Popularity', False),
            "Most Voted": ('Votes', False),
            "Quality Score": ('Quality Score', False)
        }
        
        if filters.get('sort_by') in sort_mapping:
            column, ascending = sort_mapping[filters['sort_by']]
            if column in filtered_df.columns:
                filtered_df = filtered_df.sort_values(column, ascending=ascending)
        
        return filtered_df.reset_index(drop=True)

# ═══════════════════════════════════════════════════════════════════════════════
# UI COMPONENTS
# ═══════════════════════════════════════════════════════════════════════════════

class UIComponents:
    """Reusable UI components for the application."""
    
    @staticmethod
    def render_hero_header(stats: Dict = None):
        """Render the main hero header with optional stats."""
        stats = stats or {}
        
        stats_html = ""
        if stats:
            stats_html = f"""
            <div class="hero-stats">
                <div class="hero-stat">
                    <div class="hero-stat-number">{stats.get('total_dramas', '2000+')}</div>
                    <div class="hero-stat-label">Total Dramas</div>
                </div>
                <div class="hero-stat">
                    <div class="hero-stat-number">{stats.get('avg_rating', '8.2')}</div>
                    <div class="hero-stat-label">Avg Rating</div>
                </div>
                <div class="hero-stat">
                    <div class="hero-stat-number">{stats.get('genres', '15+')}</div>
                    <div class="hero-stat-label">Genres</div>
                </div>
                <div class="hero-stat">
                    <div class="hero-stat-number">{stats.get('years', '2010-2024')}</div>
                    <div class="hero-stat-label">Years Covered</div>
                </div>
            </div>
            """
        
        st.markdown(f"""
            <div class="hero-header">
                <h1 class="hero-title">🎭 K-Drama Hub Pro</h1>
                <p class="hero-subtitle">
                    Discover, explore, and enjoy the finest Korean dramas with advanced AI-powered recommendations
                </p>
                {stats_html}
            </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def render_search_section():
        """Render the enhanced search section."""
        st.markdown("""
            <div class="search-section">
                <h2 class="search-header">🔍 Advanced Search & Discovery</h2>
            </div>
        """, unsafe_allow_html=True)
        
        # Main search bar
        search_col1, search_col2 = st.columns([3, 1])
        
        with search_col1:
            search_query = st.text_input(
                "🔍 Search K-Dramas",
                placeholder="Enter drama name, plot keywords, actor names...",
                help="Use advanced search with keywords like 'romance doctor', 'historical palace', etc.",
                key="main_search"
            )
        
        with search_col2:
            search_mode = st.selectbox(
                "Search Mode",
                ["Smart Search", "Exact Match", "Fuzzy Search"],
                help="Choose search algorithm"
            )
        
        # Quick suggestions
        if not search_query:
            st.markdown("**💡 Popular Searches:**")
            suggestions_col1, suggestions_col2, suggestions_col3, suggestions_col4 = st.columns(4)
            
            suggestions = [
                ("💕 Romance", "romance"),
                ("🏥 Medical", "medical doctor"),
                ("👑 Historical", "historical palace"),
                ("💼 Business", "business office")
            ]
            
            for i, (label, query) in enumerate(suggestions):
                with [suggestions_col1, suggestions_col2, suggestions_col3, suggestions_col4][i]:
                    if st.button(label, key=f"suggestion_{i}", use_container_width=True):
                        st.session_state.main_search = query
                        st.rerun()
        
        return search_query, search_mode
    
    @staticmethod
    def render_filter_section():
        """Render the filter section with improved layout."""
        st.markdown('<div class="filter-grid">', unsafe_allow_html=True)
        
        filter_col1, filter_col2, filter_col3 = st.columns(3)
        
        with filter_col1:
            st.markdown("""
                <div class="filter-card">
                    <div class="filter-title">📅 Date Range</div>
                </div>
            """, unsafe_allow_html=True)
            
            current_year = datetime.now().year
            year_range = st.slider(
                "Select Years",
                min_value=2010,
                max_value=current_year,
                value=(2020, current_year),
                help="Filter dramas by release year"
            )
            
            date_preset = st.selectbox(
                "Quick Presets",
                ["Custom", "Last 2 Years", "Last 5 Years", "2010s Classics", "All Time"],
                help="Quick date range presets"
            )
            
            # Apply preset
            if date_preset != "Custom":
                if date_preset == "Last 2 Years":
                    year_range = (current_year - 2, current_year)
                elif date_preset == "Last 5 Years":
                    year_range = (current_year - 5, current_year)
                elif date_preset == "2010s Classics":
                    year_range = (2010, 2019)
                elif date_preset == "All Time":
                    year_range = (2010, current_year)
        
        with filter_col2:
            st.markdown("""
                <div class="filter-card">
                    <div class="filter-title">⭐ Quality Filters</div>
                </div>
            """, unsafe_allow_html=True)
            
            rating_range = st.slider(
                "Rating Range",
                min_value=0.0,
                max_value=10.0,
                value=(7.0, 10.0),
                step=0.1,
                help="Filter by TMDb user ratings"
            )
            
            min_votes = st.number_input(
                "Minimum Votes",
                min_value=0,
                max_value=10000,
                value=50,
                step=50,
                help="Filter by number of user votes (popularity indicator)"
            )
            
            quality_filter = st.selectbox(
                "Quality Tier",
                ["All Qualities", "Premium (9.0+)", "Excellent (8.0+)", "Good (7.0+)", "Popular (Any)"],
                help="Pre-defined quality tiers"
            )
        
        with filter_col3:
            st.markdown("""
                <div class="filter-card">
                    <div class="filter-title">🎭 Genre & Style</div>
                </div>
            """, unsafe_allow_html=True)
            
            # This will be populated by the main app
            return year_range, rating_range, min_votes, quality_filter
        
        st.markdown('</div>', unsafe_allow_html=True)
        return year_range, rating_range, min_votes, quality_filter
    
    @staticmethod
    def render_results_stats(df: pd.DataFrame, filters_applied: Dict):
        """Render results statistics."""
        if df.empty:
            return
        
        total_count = len(df)
        avg_rating = df['Score'].mean()
        top_rated = df['Score'].max()
        total_votes = df['Votes'].sum()
        
        st.markdown(f"""
            <div class="results-stats">
                <div class="stat-card">
                    <div class="stat-number">{total_count}</div>
                    <div class="stat-label">Results Found</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{avg_rating:.1f}</div>
                    <div class="stat-label">Avg Rating</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{top_rated:.1f}</div>
                    <div class="stat-label">Top Rated</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{total_votes:,}</div>
                    <div class="stat-label">Total Votes</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        # Results summary
        filter_summary = []
        if filters_applied.get('search_term'):
            filter_summary.append(f"Search: '{filters_applied['search_term']}'")
        if filters_applied.get('genres'):
            genres_text = ', '.join(filters_applied['genres'][:2])
            if len(filters_applied['genres']) > 2:
                genres_text += f" +{len(filters_applied['genres']) - 2} more"
            filter_summary.append(f"Genres: {genres_text}")
        if filters_applied.get('min_rating', 0) > 0 or filters_applied.get('max_rating', 10) < 10:
            filter_summary.append(f"Rating: {filters_applied.get('min_rating', 0)}-{filters_applied.get('max_rating', 10)}⭐")
        
        summary_text = " | ".join(filter_summary) if filter_summary else "No active filters"
        
        st.markdown(f"""
            <div class="results-header">
                <strong>📊 Showing {total_count} K-Dramas</strong><br>
                <small style="color: var(--text-muted);">{summary_text}</small>
            </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def render_drama_card(row: pd.Series, rank: int, tmdb_client):
        """Render an enhanced drama card."""
        # Get trailer
        trailer = tmdb_client.get_trailer(row['ID'])
        
        # Handle missing poster
        poster_url = row['Poster URL'] if row['Poster URL'] else 'https://via.placeholder.com/500x750/2d2d44/ffffff?text=No+Image'
        
        # Format date safely
        try:
            formatted_date = row['Aired Date'].strftime('%b %d, %Y')
            year = row['Aired Date'].year
        except:
            formatted_date = "Unknown Date"
            year = "Unknown"
        
        # Quality indicator
        quality_score = row.get('Quality Score', 0)
        if quality_score >= 90:
            quality_badge = "PREMIUM"
            quality_class = "premium"
        elif quality_score >= 80:
            quality_badge = "EXCELLENT"
            quality_class = "excellent"
        elif quality_score >= 70:
            quality_badge = "GOOD"
            quality_class = "good"
        else:
            quality_badge = "POPULAR"
            quality_class = "popular"
        
        # Genres HTML
        genres_html = "".join([
            f'<span class="genre-tag">{genre}</span>' 
            for genre in row['Genre Names'][:4]
        ])
        
        # Description
        description = row['Overview'] if row['Overview'] else 'No description available.'
        
        # Action buttons
        if trailer:
            trailer_button = f'<a href="{trailer}" target="_blank" class="btn-primary">▶️ Watch Trailer</a>'
        else:
            trailer_button = '<div class="btn-disabled">🚫 No Trailer</div>'
        
        # Card HTML
        card_html = f"""
        <div class="drama-card">
            <div class="card-image-container">
                <div class="rank-badge">#{rank}</div>
                <div class="quality-badge {quality_class}">{quality_badge}</div>
                <img src="{poster_url}" class="card-image" alt="{row['Name']}" loading="lazy">
            </div>
            <div class="card-content">
                <h3 class="drama-title">{row['Name']} ({year})</h3>
                <div class="drama-meta">
                    <div class="rating-badge">⭐ {row['Score']:.1f}</div>
                    <div class="date-badge">📅 {formatted_date}</div>
                    <div class="votes-info">👥 {row['Votes']:,} votes</div>
                </div>
                <div class="genre-container">
                    {genres_html}
                </div>
                <div class="drama-description">
                    {description}
                </div>
                <div class="action-buttons">
                    {trailer_button}
                    <button class="btn-secondary" onclick="alert('More details feature coming soon!')">📖 Details</button>
                </div>
            </div>
        </div>
        """
        
        return card_html
    
    @staticmethod
    def render_no_results(filters_applied: Dict):
        """Render no results state."""
        reasons = []
        if filters_applied.get('search_term'):
            reasons.append(f"search term '{filters_applied['search_term']}'")
        if filters_applied.get('genres'):
            reasons.append(f"selected genres")
        if filters_applied.get('min_rating', 0) > 0:
            reasons.append(f"rating requirements")
        
        reason_text = " and ".join(reasons) if reasons else "current filters"
        
        st.markdown(f"""
            <div class="no-results">
                <div class="no-results-icon">😔</div>
                <h2>No K-Dramas Found</h2>
                <p>We couldn't find any dramas matching your {reason_text}.</p>
                <p><strong>Try these suggestions:</strong></p>
                <ul style="text-align: left; display: inline-block; margin-top: 1rem;">
                    <li>🔍 Use broader search terms</li>
                    <li>🎭 Select fewer or different genres</li>
                    <li>⭐ Adjust the rating range</li>
                    <li>📅 Expand the year range</li>
                    <li>🔄 Clear all filters and start fresh</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN APPLICATION
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Main application entry point."""
    # Load CSS
    load_custom_css()
    
    # Initialize session state
    if 'last_search' not in st.session_state:
        st.session_state.last_search = ""
    if 'cache_timestamp' not in st.session_state:
        st.session_state.cache_timestamp = datetime.now()
    
    # Initialize clients
    tmdb_client = TMDbClient()
    
    # Get genre mapping
    with st.spinner("🎭 Loading genres..."):
        genre_map = tmdb_client.get_genres()
    
    if not genre_map:
        st.error("⚠️ Failed to load genres. Please refresh the page.")
        return
    
    processor = DramaProcessor(genre_map)
    ui = UIComponents()
    
    # Hero header
    ui.render_hero_header()
    
    # Search section
    search_query, search_mode = ui.render_search_section()
    
    # Filter section
    year_range, rating_range, min_votes, quality_filter = ui.render_filter_section()
    
    # Genre selection (continued in filter section)
    with st.container():
        available_genres = sorted([g for g in genre_map.values() if g])
        selected_genres = st.multiselect(
            "🎭 Select Genres",
            available_genres,
            help="Choose one or more genres to filter results"
        )
    
    # Sort and display options
    sort_col1, sort_col2, sort_col3 = st.columns([2, 1, 1])
    
    with sort_col1:
        sort_by = st.selectbox(
            "📊 Sort Results By",
            [
                "Quality Score",
                "Rating (High to Low)",
                "Rating (Low to High)", 
                "Release Date (Newest)",
                "Release Date (Oldest)",
                "Popularity",
                "Most Voted"
            ],
            help="Choose sorting method"
        )
    
    with sort_col2:
        results_per_page = st.selectbox(
            "📄 Results Per Page",
            [12, 24, 48, 96],
            index=1,
            help="Number of dramas to display"
        )
    
    with sort_col3:
        view_mode = st.selectbox(
            "👁️ View Mode",
            ["Grid View", "List View", "Compact"],
            help="Choose display layout"
        )
    
    # Apply quality filter to rating range
    if quality_filter != "All Qualities":
        if quality_filter == "Premium (9.0+)":
            rating_range = (9.0, 10.0)
        elif quality_filter == "Excellent (8.0+)":
            rating_range = (8.0, 10.0)
        elif quality_filter == "Good (7.0+)":
            rating_range = (7.0, 10.0)
    
    # Action buttons
    action_col1, action_col2, action_col3 = st.columns([1, 1, 1])
    
    with action_col1:
        search_clicked = st.button("🔍 Search Dramas", type="primary", use_container_width=True)
    
    with action_col2:
        if st.button("🔄 Reset Filters", use_container_width=True):
            # Clear session state and rerun
            for key in list(st.session_state.keys()):
                if key.startswith('main_search') or key.startswith('filter_'):
                    del st.session_state[key]
            st.rerun()
    
    with action_col3:
        if st.button("🎲 Random Discovery", use_container_width=True):
            # Set random search parameters
            import random
            random_genres = random.sample(available_genres, k=random.randint(1, 3))
            st.session_state.update({
                'random_genres': random_genres,
                'random_year': random.randint(2015, datetime.now().year),
                'random_rating': random.uniform(7.0, 10.0)
            })
    
    # Build filters dictionary
    filters = {
        'search_term': search_query,
        'genres': selected_genres,
        'min_rating': rating_range[0],
        'max_rating': rating_range[1],
        'start_year': year_range[0],
        'end_year': year_range[1],
        'sort_by': sort_by,
        'min_votes': min_votes
    }
    
    # Handle random discovery
    if 'random_genres' in st.session_state:
        filters.update({
            'genres': st.session_state.get('random_genres', []),
            'start_year': st.session_state.get('random_year', year_range[0]),
            'min_rating': st.session_state.get('random_rating', rating_range[0])
        })
        # Clear random state
        for key in ['random_genres', 'random_year', 'random_rating']:
            if key in st.session_state:
                del st.session_state[key]
    
    # Data fetching and processing
    with st.spinner("🔍 Discovering amazing K-Dramas..."):
        try:
            # Fetch data
            if search_query:
                raw_data = tmdb_client.search_dramas(search_query)
            else:
                raw_data = tmdb_client.discover_dramas(year_range[0], year_range[1])
            
            # Process data
            if raw_data:
                df = processor.process_raw_data(raw_data)
                filtered_df = processor.filter_dramas(df, filters)
                displayed_df = filtered_df.head(results_per_page)
            else:
                df = pd.DataFrame()
                filtered_df = pd.DataFrame()
                displayed_df = pd.DataFrame()
        
        except Exception as e:
            st.error(f"⚠️ Error fetching data: {str(e)}")
            logger.error(f"Data fetching error: {str(e)}")
            return
    
    # Display results
    if not displayed_df.empty:
        # Results statistics
        ui.render_results_stats(filtered_df, filters)
        
        # Drama cards
        if view_mode == "Grid View":
            cols = st.columns(3)
            for i, (_, row) in enumerate(displayed_df.iterrows()):
                with cols[i % 3]:
                    card_html = ui.render_drama_card(row, i + 1, tmdb_client)
                    st.markdown(card_html, unsafe_allow_html=True)
                    
                    # Expandable details
                    with st.expander("📖 More Details", expanded=False):
                        detail_col1, detail_col2 = st.columns([1, 1])
                        
                        with detail_col1:
                            st.markdown("### 📝 Synopsis")
                            st.write(row['Overview'] if row['Overview'] else 'No synopsis available.')
                            
                            st.markdown("### 🎭 Genres")
                            for genre in row['Genre Names']:
                                st.markdown(f"• `{genre}`")
                        
                        with detail_col2:
                            st.markdown("### 📊 Ratings & Stats")
                            st.metric("TMDb Score", f"{row['Score']:.1f}/10")
                            st.metric("Total Votes", f"{row['Votes']:,}")
                            st.metric("Quality Score", f"{row.get('Quality Score', 0):.0f}/100")
                            
                            st.markdown("### 📅 Release Info")
                            try:
                                st.write(f"**First Aired:** {row['Aired Date'].strftime('%B %d, %Y')}")
                                st.write(f"**Year:** {row['Aired Date'].year}")
                            except:
                                st.write("**Release Date:** Unknown")
                            
                            # Trailer section
                            trailer = tmdb_client.get_trailer(row['ID'])
                            if trailer:
                                st.markdown("### 🎬 Trailer")
                                st.markdown(f"[▶️ Watch on YouTube]({trailer})")
        
        # Pagination info
        if len(filtered_df) > results_per_page:
            remaining = len(filtered_df) - results_per_page
            st.info(f"📄 Showing first {len(displayed_df)} of {len(filtered_df)} results. {remaining} more available.")
    
    else:
        # No results
        ui.render_no_results(filters)
    
    # Sidebar with additional info
    with st.sidebar:
        st.markdown("### 📊 Search Statistics")
        if not df.empty:
            st.metric("Total Found", len(df))
            st.metric("After Filters", len(filtered_df))
            st.metric("Displayed", len(displayed_df))
        
        st.markdown("### 🔧 Advanced Options")
        
        # Cache management
        if st.button("🗑️ Clear Cache"):
            st.cache_data.clear()
            st.success("Cache cleared!")
        
        # Export options
        if not displayed_df.empty:
            st.markdown("### 📤 Export Results")
            
            # Prepare export data
            export_df = displayed_df[['Name', 'Score', 'Aired Date', 'Genre Names']].copy()
            export_df['Genres'] = export_df['Genre Names'].apply(lambda x: ', '.join(x))
            export_df = export_df.drop('Genre Names', axis=1)
            
            csv = export_df.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"kdrama_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        st.markdown("### ℹ️ About")
        st.markdown("""
        **K-Drama Hub Pro** uses The Movie Database (TMDb) API to provide 
        comprehensive information about Korean dramas.
        
        **Features:**
        - 🔍 Advanced search & filtering
        - ⭐ Quality scoring system  
        - 🎬 Trailer integration
        - 📊 Detailed statistics
        - 📱 Responsive design
        """)

if __name__ == "__main__":
    main()