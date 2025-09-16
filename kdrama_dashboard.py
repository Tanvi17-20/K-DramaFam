# import streamlit as st
# import pandas as pd
# import requests
# from datetime import datetime
# from requests.adapters import HTTPAdapter, Retry

# TMDB_API_KEY = "1ed561fb37e519f53ad157c9d47498b8"  # ← Replace this with your TMDb API key
# BASE_URL = "https://api.themoviedb.org/3"
# IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# # Setup HTTP session with retry
# session = requests.Session()
# retries = Retry(total=3, backoff_factor=1)
# session.mount("https://", HTTPAdapter(max_retries=retries))

# START_YEAR = 2018
# END_YEAR = 2025

# @st.cache_data(show_spinner=True)
# def fetch_kdramas(year, month):
#     dramas, page, total_pages = [], 1, 1

#     while page <= total_pages:
#         url = f"{BASE_URL}/discover/tv"
#         params = {
#             "api_key":  "1ed561fb37e519f53ad157c9d47498b8",
#             "language": "en-US",
#             "sort_by": "vote_average.desc",
#             "first_air_date.gte": f"{year}-{month:02d}-01",
#             "first_air_date.lte": f"{year}-{month:02d}-31",
#             "with_original_language": "ko",
#             "vote_count.gte": 10,
#             "page": page,
#         }
#         response = session.get(url, params=params).json()
#         if "results" in response:
#             dramas.extend(response["results"])
#             total_pages = response.get("total_pages", 1)
#             page += 1
#         else:
#             break

#     df = pd.DataFrame(dramas)
#     if not df.empty:
#         df = df[['id', 'name', 'overview', 'first_air_date', 'vote_average', 'vote_count', 'poster_path']]
#         df.columns = ['ID', 'Name', 'Overview', 'Aired Date', 'Score', 'Votes', 'Poster']
#         df['Aired Date'] = pd.to_datetime(df['Aired Date'], errors='coerce')
#         df['Poster URL'] = IMAGE_BASE_URL + df['Poster'].fillna('')  # handle missing posters
#         df = df.sort_values(by='Score', ascending=False).head(10)
#     return df

# st.title("🎬 Top 10 K-Dramas")

# now = datetime.now()
# default_year = min(max(now.year, START_YEAR), END_YEAR)
# default_month = now.month

# years = list(range(END_YEAR, START_YEAR - 1, -1))
# months = {1:"January",2:"February",3:"March",4:"April",5:"May",6:"June",
#           7:"July",8:"August",9:"September",10:"October",11:"November",12:"December"}

# # Sidebar filters
# selected_year = st.sidebar.selectbox("Select Year", years, index=years.index(default_year))
# selected_month_name = st.sidebar.selectbox("Select Month", list(months.values()), index=default_month-1)
# selected_month = list(months.keys())[list(months.values()).index(selected_month_name)]

# # Fetch data
# with st.spinner("Fetching K-Dramas..."):
#     kdramas = fetch_kdramas(selected_year, selected_month)

# if not kdramas.empty:
#     st.subheader(f"📅 {selected_month_name} {selected_year}")
#     for idx, row in kdramas.iterrows():
#         cols = st.columns([1, 3])
#         with cols[0]:
#             if row['Poster']:
#                 st.image(row['Poster URL'], width=120)
#             else:
#                 st.text("No Image")
#         with cols[1]:
#             if st.button(f"{row['Name']} ({row['Score']:.1f}⭐)"):
#                 st.header(row['Name'])
#                 if row['Poster']:
#                     st.image(row['Poster URL'], width=300)
#                 st.write(f"**Aired Date:** {row['Aired Date'].date() if not pd.isnull(row['Aired Date']) else 'Unknown'}")
#                 st.write(f"**Rating:** {row['Score']:.1f} ({row['Votes']} votes)")
#                 st.write("**Overview:**")
#                 st.write(row['Overview'] or "No description available.")
#                 st.markdown("---")
# else:
#     st.warning("No K-Dramas found for the selected month and year.")


# import streamlit as st
# import pandas as pd
# import requests
# from datetime import datetime
# from requests.adapters import HTTPAdapter, Retry

# # ───── YOUR TMDb API KEY ─────
# TMDB_API_KEY = "1ed561fb37e519f53ad157c9d47498b8"  # Replace this!
# BASE_URL = "https://api.themoviedb.org/3"
# IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"





# # ───── STYLING ─────
# st.set_page_config(layout="wide")
# st.markdown("""
#     <style>
#     .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    
#     .card {
#     background-color: #1e1e1e; /* Match dark theme */
#     border-radius: 12px;
#     padding: 1rem;
#     margin-bottom: 1.5rem;
#     box-shadow: 0 4px 10px rgba(0,0,0,0.2);
#     transition: 0.3s;
#     height: 100%;
#     color: white;
#    }

#     .card:hover {
#         box-shadow: 0 6px 20px rgba(0,0,0,0.15);
#     }
#     .genre-badge {
#     background-color: #ff4b4b;
#     color: white;
# }
#     .trailer-btn {
#     background-color: #0072E3;
#     color: white;
# }
#     </style>
# """, unsafe_allow_html=True)

# # ───── HTTP SESSION ─────
# session = requests.Session()
# retries = Retry(total=3, backoff_factor=1)
# session.mount("https://", HTTPAdapter(max_retries=retries))

# # ───── GENRE FETCH ─────
# @st.cache_data
# def get_genre_mapping():
#     url = f"{BASE_URL}/genre/tv/list"
#     params = {"api_key": "1ed561fb37e519f53ad157c9d47498b8", "language": "en-US"}
#     res = session.get(url, params=params).json()
#     return {g["id"]: g["name"] for g in res.get("genres", [])}

# genre_map = get_genre_mapping()

# # ───── TRAILER LINK FETCH ─────
# def get_trailer(tv_id):
#     url = f"{BASE_URL}/tv/{tv_id}/videos"
#     params = {"api_key": "1ed561fb37e519f53ad157c9d47498b8", "language": "en-US"}
#     res = session.get(url, params=params).json()
#     for v in res.get("results", []):
#         if v["site"] == "YouTube" and v["type"] == "Trailer":
#             return f"https://www.youtube.com/watch?v={v['key']}"
#     return None

# # ───── MAIN KDRAMA FETCH ─────
# @st.cache_data(show_spinner=True)
# def fetch_kdramas(year, month):
#     dramas, page, total_pages = [], 1, 1
#     while page <= total_pages:
#         url = f"{BASE_URL}/discover/tv"
#         params = {
#             "api_key": "1ed561fb37e519f53ad157c9d47498b8",
#             "language": "en-US",
#             "sort_by": "vote_average.desc",
#             "first_air_date.gte": f"{year}-{month:02d}-01",
#             "first_air_date.lte": f"{year}-{month:02d}-31",
#             "with_original_language": "ko",
#             "vote_count.gte": 10,
#             "page": page
#         }
#         response = session.get(url, params=params).json()
#         if "results" in response:
#             dramas.extend(response["results"])
#             total_pages = response.get("total_pages", 1)
#             page += 1
#         else:
#             break

#     df = pd.DataFrame(dramas)
#     if not df.empty:
#         df = df[['id', 'name', 'overview', 'first_air_date', 'vote_average', 'vote_count', 'poster_path', 'genre_ids']]
#         df.columns = ['ID', 'Name', 'Overview', 'Aired Date', 'Score', 'Votes', 'Poster', 'Genres']
#         df['Aired Date'] = pd.to_datetime(df['Aired Date'], errors='coerce')
#         df['Poster URL'] = IMAGE_BASE_URL + df['Poster'].fillna('')
#         df['Genre Names'] = df['Genres'].apply(lambda ids: [genre_map.get(i, "") for i in ids])
#         df = df.sort_values(by='Score', ascending=False).head(10)
#     return df

# # ───── SIDEBAR FILTERS ─────
# now = datetime.now()
# default_year = min(max(now.year, 2020), 2025)
# default_month = now.month
# years = list(range(2025, 2019, -1))
# months = {
#     1:"January",2:"February",3:"March",4:"April",5:"May",6:"June",
#     7:"July",8:"August",9:"September",10:"October",11:"November",12:"December"
# }

# st.sidebar.header("📅 Filter")
# year = st.sidebar.selectbox("Year", years, index=years.index(default_year))
# month_name = st.sidebar.selectbox("Month", list(months.values()), index=default_month - 1)
# month = list(months.keys())[list(months.values()).index(month_name)]

# # ───── FETCH & DISPLAY ─────
# st.title("📺 Top 10 K-Dramas")
# st.caption(f"Showing top K-dramas from **{month_name} {year}** based on IMDb-style rating")

# with st.spinner("Fetching K-Dramas..."):
#     kdramas = fetch_kdramas(year, month)

# if not kdramas.empty:
#     cols = st.columns(3)
#     for i, row in kdramas.iterrows():
#         with cols[i % 3]:
#             st.markdown('<div class="card">', unsafe_allow_html=True)
#             st.image(row['Poster URL'], use_container_width=True)
#             st.markdown(f"### {row['Name']}")
#             st.markdown(f"⭐ **{row['Score']}**  |  📅 {row['Aired Date'].date()}")
#             st.markdown("<div style='margin: 6px 0'>", unsafe_allow_html=True)
#             for g in row['Genre Names']:
#                 st.markdown(f"<span class='genre-badge'>{g}</span>", unsafe_allow_html=True)
#             st.markdown("</div>", unsafe_allow_html=True)
#             with st.expander("ℹ️ More Info"):
#              st.markdown(f"**Full Description:** {row['Overview']}")
#              st.markdown(f"**Genres:** {', '.join(row['Genre Names'])}")
#              st.markdown(f"**First Aired:** {row['Aired Date'].date()}")
#              st.markdown(f"**Rating:** ⭐ {row['Score']} ({row['Votes']} votes)")

#             trailer = get_trailer(row['ID'])
#             if trailer:
#                 st.markdown(f"<a class='trailer-btn' href='{trailer}' target='_blank'>▶ Watch Trailer</a>", unsafe_allow_html=True)
#             st.markdown('</div>', unsafe_allow_html=True)
# else:
#     st.warning("No dramas found for this date.")


import streamlit as st
import pandas as pd
import requests
from datetime import datetime
from requests.adapters import HTTPAdapter, Retry
import time

# ───── YOUR TMDb API KEY ─────
TMDB_API_KEY = "1ed561fb37e519f53ad157c9d47498b8"  # Replace this!
BASE_URL = "https://api.themoviedb.org/3"
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# ───── ENHANCED STYLING ─────
st.set_page_config(
    page_title="K-Drama Hub",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    /* Global Styles */
    .stApp {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%);
        font-family: 'Inter', sans-serif;
    }
    
    /* Header Styles */
    .main-header {
        text-align: center;
        padding: 2rem 0;
        margin-bottom: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
        position: relative;
        overflow: hidden;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><defs><radialGradient id="a"><stop offset="0%" stop-color="%23ffffff" stop-opacity="0.1"/><stop offset="100%" stop-color="%23ffffff" stop-opacity="0"/></radialGradient></defs><circle cx="200" cy="200" r="100" fill="url(%23a)"/><circle cx="800" cy="300" r="150" fill="url(%23a)"/><circle cx="400" cy="700" r="120" fill="url(%23a)"/></svg>');
        pointer-events: none;
    }
    
    .main-title {
        font-size: 3.5rem;
        font-weight: 700;
        color: white;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        position: relative;
        z-index: 1;
    }
    
    .main-subtitle {
        font-size: 1.2rem;
        color: rgba(255,255,255,0.9);
        margin-top: 0.5rem;
        font-weight: 300;
        position: relative;
        z-index: 1;
    }
    
    /* Search Bar Styles */
    .search-container {
        background: linear-gradient(145deg, #1e1e2e, #2d2d44);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        border: 1px solid rgba(255,255,255,0.1);
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    }
    
    .search-title {
        color: #667eea;
        font-size: 1.5rem;
        font-weight: 600;
        margin-bottom: 1rem;
        text-align: center;
    }
    
    .filter-section {
        background: rgba(255,255,255,0.02);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255,255,255,0.05);
    }
    
    .filter-header {
        color: #f093fb;
        font-size: 1.1rem;
        font-weight: 500;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Enhanced Card Styles */
    .drama-card {
        background: linear-gradient(145deg, #1e1e2e, #2d2d44);
        border-radius: 20px;
        padding: 0;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        border: 1px solid rgba(255,255,255,0.1);
        overflow: hidden;
        position: relative;
        height: 800px;
        display: flex;
        flex-direction: column;
    }
    
    .drama-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 20px 40px rgba(102, 126, 234, 0.2);
        border-color: rgba(102, 126, 234, 0.3);
    }
    
    .drama-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #667eea, #764ba2, #f093fb);
        opacity: 0;
        transition: opacity 0.3s ease;
        z-index: 1;
    }
    
    .drama-card:hover::before {
        opacity: 1;
    }
    
    .card-image-container {
        position: relative;
        overflow: hidden;
        border-radius: 20px 20px 0 0;
        height: 400px;
    }
    
    .card-image {
        width: 100%;
        height: 100%;
        object-fit: cover;
        transition: transform 0.3s ease;
    }
    
    .drama-card:hover .card-image {
        transform: scale(1.05);
    }
    
    .rank-badge {
        position: absolute;
        top: 15px;
        left: 15px;
        background: linear-gradient(135deg, #ff6b6b, #ee5a24);
        color: white;
        padding: 0.5rem 0.8rem;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.9rem;
        z-index: 2;
        box-shadow: 0 4px 12px rgba(255, 107, 107, 0.3);
    }
    
    .card-content {
        padding: 1.5rem;
        color: white;
        display: flex;
        flex-direction: column;
        flex: 1;
    }
    
    .drama-title {
        font-size: 1.4rem;
        font-weight: 600;
        color: white;
        margin: 0 0 0.8rem 0;
        line-height: 1.3;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }
    
    .drama-meta {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin-bottom: 1rem;
        flex-wrap: wrap;
    }
    
    .rating-badge {
        background: linear-gradient(135deg, #667eea, #764ba2);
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
        color: rgba(255,255,255,0.9);
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        backdrop-filter: blur(10px);
    }
    
    .genre-container {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin: 1rem 0;
        flex-grow: 1;
    }
    
    .genre-tag {
        background: linear-gradient(135deg, #f093fb, #f5576c);
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-size: 0.8rem;
        font-weight: 500;
        border: none;
        transition: all 0.3s ease;
    }
    
    .genre-tag:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 12px rgba(240, 147, 251, 0.4);
    }
    
    .drama-description {
        font-size: 0.9rem;
        color: rgba(255,255,255,0.8);
        line-height: 1.4;
        margin: 0.8rem 0;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden;
        flex-grow: 1;
    }
    
    .votes-info {
        background: rgba(255,255,255,0.05);
        color: rgba(255,255,255,0.7);
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-size: 0.8rem;
        backdrop-filter: blur(10px);
    }
    
    .action-buttons {
        display: flex;
        gap: 0.8rem;
        margin-top: auto;
        flex-wrap: wrap;
    }
    
    .trailer-button-main {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border: none;
        padding: 0.8rem 1.2rem;
        border-radius: 25px;
        font-weight: 600;
        text-decoration: none;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        transition: all 0.3s ease;
        font-size: 0.85rem;
        flex: 1;
        justify-content: center;
        min-width: 120px;
    }
    
    .trailer-button-main:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
        background: linear-gradient(135deg, #764ba2, #667eea);
        text-decoration: none;
        color: white;
    }
    
    .details-button {
        background: rgba(255,255,255,0.1);
        color: white;
        border: 1px solid rgba(255,255,255,0.2);
        padding: 0.8rem 1.2rem;
        border-radius: 25px;
        font-weight: 500;
        text-decoration: none;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        transition: all 0.3s ease;
        font-size: 0.85rem;
        flex: 1;
        justify-content: center;
        cursor: pointer;
        min-width: 120px;
    }
    
    .details-button:hover {
        background: rgba(255,255,255,0.15);
        border-color: rgba(255,255,255,0.3);
        transform: translateY(-2px);
    }
    
    .no-trailer-main {
        background: rgba(255,255,255,0.05);
        color: rgba(255,255,255,0.5);
        padding: 0.8rem 1.2rem;
        border-radius: 25px;
        font-weight: 500;
        font-size: 0.85rem;
        text-align: center;
        flex: 1;
        min-width: 120px;
        border: 1px solid rgba(255,255,255,0.1);
    }
    
    /* Sidebar Enhancements */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #1e1e2e, #2d2d44);
        border-radius: 15px;
        padding: 1rem;
    }
    
    /* Stats Cards */
    .stats-container {
        display: flex;
        gap: 1rem;
        margin: 2rem 0;
        justify-content: center;
        flex-wrap: wrap;
    }
    
    .stat-card {
        background: linear-gradient(145deg, #1e1e2e, #2d2d44);
        border-radius: 15px;
        padding: 1.5rem;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.1);
        min-width: 120px;
        transition: all 0.3s ease;
        flex: 1;
        max-width: 200px;
    }
    
    .stat-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 24px rgba(102, 126, 234, 0.15);
    }
    
    .stat-number {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
        margin: 0;
    }
    
    .stat-label {
        font-size: 0.9rem;
        color: rgba(255,255,255,0.7);
        margin-top: 0.5rem;
    }
    
    /* Loading Animation */
    .loading-container {
        text-align: center;
        padding: 3rem;
        background: linear-gradient(145deg, #1e1e2e, #2d2d44);
        border-radius: 20px;
        margin: 2rem 0;
        border: 1px solid rgba(255,255,255,0.1);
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
    
    /* Custom Expander */
    .streamlit-expanderHeader {
        background: rgba(255,255,255,0.05) !important;
        border-radius: 10px !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
    }
    
    .streamlit-expanderContent {
        background: rgba(255,255,255,0.02) !important;
        border-radius: 0 0 10px 10px !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-top: none !important;
    }
    
    /* No Results */
    .no-results {
        text-align: center;
        padding: 3rem;
        color: rgba(255,255,255,0.7);
        background: linear-gradient(145deg, #1e1e2e, #2d2d44);
        border-radius: 20px;
        border: 1px solid rgba(255,255,255,0.1);
        margin: 2rem 0;
    }
    
    .no-results h2 {
        color: #667eea;
        margin-bottom: 1rem;
    }
    
    /* Results Info */
    .results-info {
        background: linear-gradient(145deg, #1e1e2e, #2d2d44);
        border-radius: 15px;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255,255,255,0.1);
        color: rgba(255,255,255,0.8);
        text-align: center;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .main-title {
            font-size: 2.5rem;
        }
        
        .drama-meta {
            flex-direction: column;
            align-items: flex-start;
            gap: 0.5rem;
        }
        
        .stats-container {
            flex-direction: column;
        }
        
        .main .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #1e1e2e;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #667eea;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #764ba2;
    }
    </style>
""", unsafe_allow_html=True)

# ───── HTTP SESSION ─────
@st.cache_resource
def get_session():
    session = requests.Session()
    retries = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retries))
    return session

session = get_session()

# ───── GENRE FETCH ─────
@st.cache_data(ttl=3600)  # Cache for 1 hour
def get_genre_mapping():
    try:
        url = f"{BASE_URL}/genre/tv/list"
        params = {"api_key": TMDB_API_KEY, "language": "en-US"}
        res = session.get(url, params=params, timeout=10)
        res.raise_for_status()
        data = res.json()
        return {g["id"]: g["name"] for g in data.get("genres", [])}
    except Exception as e:
        st.error(f"Error fetching genres: {str(e)}")
        return {}

genre_map = get_genre_mapping()

# ───── TRAILER LINK FETCH ─────
@st.cache_data(ttl=3600)
def get_trailer(tv_id):
    try:
        url = f"{BASE_URL}/tv/{tv_id}/videos"
        params = {"api_key": TMDB_API_KEY, "language": "en-US"}
        res = session.get(url, params=params, timeout=10)
        res.raise_for_status()
        data = res.json()
        
        for v in data.get("results", []):
            if v["site"] == "YouTube" and v["type"] == "Trailer":
                return f"https://www.youtube.com/watch?v={v['key']}"
        return None
    except Exception:
        return None

# ───── ENHANCED KDRAMA FETCH WITH SEARCH ─────
@st.cache_data(ttl=1800, show_spinner=False)  # Cache for 30 minutes
def fetch_kdramas_with_search(start_year, end_year, search_query=""):
    try:
        dramas = []
        
        # If there's a search query, use search endpoint
        if search_query:
            url = f"{BASE_URL}/search/tv"
            for page in range(1, 6):  # Search first 5 pages
                params = {
                    "api_key": TMDB_API_KEY,
                    "language": "en-US",
                    "query": search_query,
                    "page": page
                }
                
                response = session.get(url, params=params, timeout=15)
                response.raise_for_status()
                data = response.json()
                
                if "results" in data and data["results"]:
                    # Filter for Korean dramas
                    korean_dramas = [d for d in data["results"] if d.get("original_language") == "ko"]
                    dramas.extend(korean_dramas)
                else:
                    break
                    
                time.sleep(0.1)
        else:
            # Use discover endpoint for browsing
            for year in range(start_year, end_year + 1):
                for page in range(1, 4):  # Limit pages per year
                    url = f"{BASE_URL}/discover/tv"
                    params = {
                        "api_key": TMDB_API_KEY,
                        "language": "en-US",
                        "sort_by": "vote_average.desc",
                        "first_air_date.gte": f"{year}-01-01",
                        "first_air_date.lte": f"{year}-12-31",
                        "with_original_language": "ko",
                        "vote_count.gte": 5,
                        "page": page
                    }
                    
                    response = session.get(url, params=params, timeout=15)
                    response.raise_for_status()
                    data = response.json()
                    
                    if "results" in data and data["results"]:
                        dramas.extend(data["results"])
                    else:
                        break
                        
                    time.sleep(0.1)

        # Convert to DataFrame and process
        if dramas:
            df = pd.DataFrame(dramas)
            
            # Remove duplicates
            df = df.drop_duplicates(subset=['id'])
            
            # Select and rename columns
            required_cols = ['id', 'name', 'overview', 'first_air_date', 'vote_average', 'vote_count', 'poster_path', 'genre_ids', 'popularity']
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
            
            # Process data
            df['Aired Date'] = pd.to_datetime(df['Aired Date'], errors='coerce')
            df['Poster URL'] = df['Poster'].apply(lambda x: IMAGE_BASE_URL + x if pd.notna(x) and x else '')
            df['Genre Names'] = df['Genres'].apply(lambda ids: [genre_map.get(i, "") for i in ids if genre_map.get(i, "")] if isinstance(ids, list) else [])
            
            # Add popularity score if not available
            if 'Popularity' not in df.columns:
                df['Popularity'] = df['Score'] * df['Votes'] / 100
            
            # Filter out entries with missing essential data
            df = df.dropna(subset=['Name', 'Aired Date'])
            df = df[df['Score'] > 0]  # Remove entries with 0 rating
            
            # Filter by year range if not searching
            if not search_query:
                df = df[
                    (df['Aired Date'].dt.year >= start_year) & 
                    (df['Aired Date'].dt.year <= end_year)
                ]
            
            return df.reset_index(drop=True)
        
        return pd.DataFrame()
        
    except Exception as e:
        st.error(f"Error fetching K-dramas: {str(e)}")
        return pd.DataFrame()

# ───── SEARCH AND FILTER FUNCTIONS ─────
def filter_dramas(df, search_term, selected_genres, min_rating, max_rating, sort_by):
    """Apply all filters to the drama dataframe"""
    if df.empty:
        return df
    
    filtered_df = df.copy()
    
    # Text search filter
    if search_term:
        search_mask = (
            filtered_df['Name'].str.contains(search_term, case=False, na=False) |
            filtered_df['Overview'].str.contains(search_term, case=False, na=False)
        )
        filtered_df = filtered_df[search_mask]
    
    # Genre filter
    if selected_genres:
        genre_mask = filtered_df['Genre Names'].apply(
            lambda genres: any(genre in selected_genres for genre in genres)
        )
        filtered_df = filtered_df[genre_mask]
    
    # Rating filter
    filtered_df = filtered_df[
        (filtered_df['Score'] >= min_rating) & 
        (filtered_df['Score'] <= max_rating)
    ]
    
    # Sort results
    if sort_by == "Rating (High to Low)" and 'Score' in filtered_df.columns:
        filtered_df = filtered_df.sort_values('Score', ascending=False)
    elif sort_by == "Rating (Low to High)" and 'Score' in filtered_df.columns:
        filtered_df = filtered_df.sort_values('Score', ascending=True)
    elif sort_by == "Release Date (Newest)" and 'Aired Date' in filtered_df.columns:
        filtered_df = filtered_df.sort_values('Aired Date', ascending=False)
    elif sort_by == "Release Date (Oldest)" and 'Aired Date' in filtered_df.columns:
        filtered_df = filtered_df.sort_values('Aired Date', ascending=True)
    elif sort_by == "Popularity" and 'Popularity' in filtered_df.columns:
        filtered_df = filtered_df.sort_values('Popularity', ascending=False)
    elif sort_by == "Most Voted" and 'Votes' in filtered_df.columns:
        filtered_df = filtered_df.sort_values('Votes', ascending=False)
    
    return filtered_df.reset_index(drop=True)

# ───── MAIN HEADER ─────
st.markdown(f"""
    <div class="main-header">
        <h1 class="main-title">🎭 K-Drama Hub</h1>
        <p class="main-subtitle">Discover and explore the best Korean dramas with advanced search & filtering</p>
    </div>
""", unsafe_allow_html=True)

# ───── ENHANCED SEARCH & FILTER SECTION ─────
st.markdown("""
    <div class="search-container">
        <h2 class="search-title">🔍 Advanced Search & Filters</h2>
    </div>
""", unsafe_allow_html=True)

# Create columns for better layout
search_col1, search_col2 = st.columns([2, 1])

with search_col1:
    # Search bar
    search_query = st.text_input(
        "🔍 Search K-Dramas",
        placeholder="Search by drama name, plot keywords, etc...",
        help="Search for dramas by title or keywords in the description"
    )

with search_col2:
    # Quick search suggestions
    st.markdown("**💡 Quick Search:**")
    search_suggestions = ["Romance", "Thriller", "Historical", "Comedy", "Crime"]
    selected_suggestion = st.selectbox("Or choose a suggestion:", [""] + search_suggestions)
    if selected_suggestion and not search_query:
        search_query = selected_suggestion

# Filter columns
filter_col1, filter_col2, filter_col3 = st.columns(3)

with filter_col1:
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown('<div class="filter-header">📅 Date Range</div>', unsafe_allow_html=True)
    
    # Year range selector
    current_year = datetime.now().year
    year_range = st.slider(
        "Select Year Range",
        min_value=2010,
        max_value=current_year,
        value=(2020, current_year),
        step=1,
        help="Select the range of years to search in"
    )
    start_year, end_year = year_range
    st.markdown('</div>', unsafe_allow_html=True)

with filter_col2:
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown('<div class="filter-header">⭐ Rating Filter</div>', unsafe_allow_html=True)
    
    # Rating range slider
    rating_range = st.slider(
        "Minimum Rating",
        min_value=0.0,
        max_value=10.0,
        value=(7.0, 10.0),
        step=0.1,
        help="Filter dramas by their TMDb rating"
    )
    min_rating, max_rating = rating_range
    st.markdown('</div>', unsafe_allow_html=True)

with filter_col3:
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown('<div class="filter-header">🎭 Genre Filter</div>', unsafe_allow_html=True)
    
    # Genre multiselect
    available_genres = sorted([g for g in genre_map.values() if g])
    selected_genres = st.multiselect(
        "Select Genres",
        available_genres,
        help="Filter by one or more genres"
    )
    st.markdown('</div>', unsafe_allow_html=True)

# Sorting options
sort_col1, sort_col2, sort_col3 = st.columns([1, 1, 1])

with sort_col1:
    sort_by = st.selectbox(
        "📊 Sort By",
        [
            "Rating (High to Low)",
            "Rating (Low to High)",
            "Release Date (Newest)",
            "Release Date (Oldest)",
            "Popularity",
            "Most Voted"
        ],
        help="Choose how to sort the results"
    )

with sort_col2:
    results_per_page = st.selectbox(
        "📄 Results Per Page",
        [10, 20, 50, 100],
        index=0,
        help="Number of dramas to display"
    )

with sort_col3:
    # Apply filters button
    apply_filters = st.button("🎯 Apply Filters", type="primary", use_container_width=True)

# Add a reset filters button
if st.button("🔄 Reset All Filters", use_container_width=True):
    st.rerun()

# ───── FETCH & DISPLAY ─────
# Show loading state
loading_placeholder = st.empty()

# Create a unique cache key
cache_key = f"{start_year}_{end_year}_{search_query}"

# Fetch data with search capability
with st.spinner("🔍 Searching for K-Dramas..."):
    kdramas = fetch_kdramas_with_search(start_year, end_year, search_query)

# Apply filters to the fetched data
if not kdramas.empty:
    filtered_kdramas = filter_dramas(
        kdramas, 
        search_query if not search_query else "", 
        selected_genres, 
        min_rating, 
        max_rating, 
        sort_by
    )
    
    # Limit results
    displayed_kdramas = filtered_kdramas.head(results_per_page)
else:
    filtered_kdramas = pd.DataFrame()
    displayed_kdramas = pd.DataFrame()

# ───── RESULTS INFO ─────
if not kdramas.empty:
    total_found = len(kdramas)
    total_filtered = len(filtered_kdramas)
    
    # Results summary
    if search_query:
        search_info = f"Search: '{search_query}'"
    else:
        search_info = f"Browse: {start_year}-{end_year}"
    
    filter_info = []
    if selected_genres:
        filter_info.append(f"Genres: {', '.join(selected_genres[:3])}{' +more' if len(selected_genres) > 3 else ''}")
    if min_rating > 0 or max_rating < 10:
        filter_info.append(f"Rating: {min_rating}-{max_rating}⭐")
    
    filter_text = " | ".join(filter_info) if filter_info else "No additional filters"
    
    st.markdown(f"""
        <div class="results-info">
            <strong>📊 Results:</strong> Showing {len(displayed_kdramas)} of {total_filtered} dramas 
            ({total_found} total found)<br>
            <strong>🔍 {search_info}</strong> | {filter_text} | Sorted by {sort_by}
        </div>
    """, unsafe_allow_html=True)

# Display results
if not displayed_kdramas.empty:
    # Stats Cards for filtered results
    avg_rating = displayed_kdramas['Score'].mean()
    total_dramas = len(displayed_kdramas)
    top_rated = displayed_kdramas['Score'].max()
    total_votes = displayed_kdramas['Votes'].sum()
    
    st.markdown(f"""
        <div class="stats-container">
            <div class="stat-card">
                <div class="stat-number">{total_dramas}</div>
                <div class="stat-label">Displayed</div>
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
    
   
    
    # if search_query:
    #     st.sidebar.markdown(f"**🔍 Search:** {search_query}")
    # if selected_genres:
    #     st.sidebar.markdown(f"**🎭 Genres:** {', '.join(selected_genres[:2])}")
    
    # Drama Cards
    cols = st.columns(3)
    for i, row in displayed_kdramas.iterrows():
        with cols[i % 3]:
            # Get trailer
            trailer = get_trailer(row['ID'])
            
            # Card HTML with ranking
            rank = i + 1
            genres_html = "".join([f'<span class="genre-tag">{g}</span>' for g in row['Genre Names'][:3]])
            
            # Handle missing poster
            poster_url = row['Poster URL'] if row['Poster URL'] else 'https://via.placeholder.com/500x750/2d2d44/ffffff?text=No+Image'
            
            # Format date safely
            try:
                formatted_date = row['Aired Date'].strftime('%b %d, %Y')
                year = row['Aired Date'].year
            except:
                formatted_date = "Unknown Date"
                year = "Unknown"
            
            # Truncate description for card display
            description = row['Overview'] if row['Overview'] else 'No description available.'
            
            # Create action buttons
            if trailer:
                trailer_button = f'<a href="{trailer}" target="_blank" class="trailer-button-main">▶️ Watch Trailer</a>'
            else:
                trailer_button = '<div class="no-trailer-main">🚫 No Trailer</div>'
            
            card_html = f"""
            <div class="drama-card">
                <div class="card-image-container">
                    <div class="rank-badge">#{rank}</div>
                    <img src="{poster_url}" class="card-image" alt="{row['Name']}">
                </div>
                <div class="card-content">
                    <h3 class="drama-title">{row['Name']} ({year})</h3>
                    <div class="drama-meta">
                        <div class="rating-badge">⭐ {row['Score']}</div>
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
                    </div>
                </div>
            </div>
            """
            
            st.markdown(card_html, unsafe_allow_html=True)
            
            # More Info expandable section
            with st.expander("📖 More Info", expanded=False):
                # Plot Summary Section
                st.markdown("### 📝 Plot Summary")
                st.write(f"{row['Overview'] if row['Overview'] else 'No description available.'}")
                
                # Create columns for details
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.markdown("### 🎭 Genres")
                    if row['Genre Names']:
                        for genre in row['Genre Names']:
                            st.markdown(f"• `{genre}`")
                    else:
                        st.markdown("No genres available")
                        
                    st.markdown("### 📊 Rating Details")
                    st.metric("TMDb Rating", f"{row['Score']}/10")
                    st.metric("Community Votes", f"{row['Votes']:,}")
                
                with col2:
                    st.markdown("### 📅 Release Information")
                    st.markdown(f"**First Aired:** {formatted_date}")
                    st.markdown(f"**Year:** {year}")
                    st.markdown(f"**Current Rank:** #{rank}")
                    
                    popularity_score = "High" if row['Score'] >= 8.0 else "Medium" if row['Score'] >= 7.0 else "Good"
                    st.metric("Popularity Level", popularity_score)
                    
                    if 'Popularity' in row:
                        st.metric("TMDb Popularity", f"{row['Popularity']:.0f}")
                    
                    if trailer:
                        st.markdown("### 🎬 Trailer")
                        st.markdown(f"[▶️ Watch on YouTube]({trailer})")
                        
                        # Embed YouTube trailer
                        video_id = trailer.split('v=')[1].split('&')[0] if 'v=' in trailer else None
                        if video_id:
                            st.video(f"https://www.youtube.com/watch?v={video_id}")
                    else:
                        st.markdown("### 🎬 Trailer")
                        st.info("🚫 No trailer available")

else:
    # No results found
    no_results_reason = []
    if search_query:
        no_results_reason.append(f"search term '{search_query}'")
    if selected_genres:
        no_results_reason.append(f"genres: {', '.join(selected_genres)}")
    if min_rating > 0 or max_rating < 10:
        no_results_reason.append(f"rating range {min_rating}-{max_rating}")
    
    reason_text = " and ".join(no_results_reason) if no_results_reason else f"the year range {start_year}-{end_year}"
    
    st.markdown(f"""
        <div class="no-results">
            <h2>😔 No K-Dramas Found</h2>
            <p>No dramas match your criteria for <strong>{reason_text}</strong>.</p>
            <p>Try:</p>
            <ul style="text-align: left; display: inline-block;">
                <li>Broadening your search terms</li>
                <li>Selecting fewer genres</li>
                <li>Adjusting the rating range</li>
                <li>Expanding the year range</li>
                <li>Clearing all filters</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)
    
    # Clear sidebar stats
    st.sidebar.info("No data available for the current filters.")



