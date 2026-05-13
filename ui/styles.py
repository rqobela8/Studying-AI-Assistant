import streamlit as st


def inject_styles() -> None:
    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600&family=Source+Sans+3:wght@400;500;600&display=swap');

          html, body, [class*="css"] { font-family: 'Source Sans 3', sans-serif; }
          .stApp { background: #0a1628; color: #e8ecf4; }
          section[data-testid="stSidebar"] {
            background: #071020;
            border-right: 1px solid #1e3a5f;
          }
          section[data-testid="stSidebar"] * { color: #c0cedf; }
          .block-container { padding-top: 1.4rem; max-width: 1320px; }

          .tsu-logo {
            width: 58px; height: 58px; border-radius: 50%;
            background: #0d2044; border: 1.5px solid #c9a227;
            display: flex; align-items: center; justify-content: center;
            font-family: 'Playfair Display', serif; font-size: 16px;
            font-weight: 600; color: #c9a227; margin: 4px auto 10px;
          }
          .side-title {
            text-align: center; font-family: 'Playfair Display', serif;
            color: #e8ecf4; line-height: 1.3; margin-bottom: 2px;
          }
          .side-subtitle {
            text-align: center; color: #c9a227; font-size: 11px;
            letter-spacing: 1px; text-transform: uppercase; margin-bottom: 20px;
          }

          .topbar {
            display: flex; justify-content: space-between; align-items: flex-start;
            border-bottom: 1px solid #1e3a5f; padding-bottom: 14px;
            margin-bottom: 16px;
          }
          .page-title {
            font-family: 'Playfair Display', serif; font-size: 30px;
            font-weight: 600; color: #e8ecf4; margin: 0;
          }
          .page-subtitle { color: #8ba3c4; font-size: 14px; margin-top: 2px; }
          .badge-row {
            display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end;
          }
          .badge-pill {
            font-size: 12px; padding: 5px 11px; border-radius: 999px;
            background: #0d2044; border: 1px solid #1e3a5f;
            color: #8ba3c4; font-weight: 600;
          }
          .badge-pill.gold {
            background: #1a1200; border-color: #c9a227; color: #c9a227;
          }

          .stat-grid {
            display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 10px; margin-bottom: 12px;
          }
          .stat-card, .subject-card, .panel-card {
            background: #0d2044; border: 1px solid #1e3a5f; border-radius: 8px;
          }
          .stat-card { padding: 14px 16px; text-align: center; }
          .stat-num {
            font-family: 'Playfair Display', serif; font-size: 28px;
            color: #c9a227; line-height: 1; margin-bottom: 6px;
          }
          .stat-lbl {
            color: #6f89ad; text-transform: uppercase; letter-spacing: .08em;
            font-size: 11px; font-weight: 600;
          }

          .subject-grid {
            display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 10px; margin-bottom: 14px;
          }
          .subject-card { padding: 13px 15px; }
          .subj-label {
            color: #6f89ad; font-size: 10px; text-transform: uppercase;
            letter-spacing: .1em; font-weight: 700; margin-bottom: 4px;
          }
          .subj-name {
            color: #e8ecf4; font-weight: 600; font-size: 14px; margin-bottom: 9px;
          }
          .progress-bar {
            height: 3px; background: #1e3a5f; border-radius: 3px; overflow: hidden;
          }
          .progress-fill { height: 100%; background: #c9a227; }
          .progress-text { color: #6f89ad; font-size: 11px; margin-top: 5px; }

          .panel-card { padding: 16px; margin-bottom: 12px; }
          .panel-title {
            display: flex; align-items: center; gap: 8px; color: #c0cedf;
            font-weight: 700; margin-bottom: 10px;
          }
          .gold-dot {
            width: 8px; height: 8px; border-radius: 50%;
            background: #c9a227; display: inline-block;
          }

          .thinking-card {
            display: inline-flex; align-items: center; gap: 8px; color: #c0cedf;
            background: #071020; border: 1px solid #1e3a5f;
            border-radius: 8px; padding: 9px 12px; width: fit-content;
            max-width: 100%;
          }
          .thinking-title { font-weight: 600; color: #e8ecf4; font-size: 13px; }
          .thinking-dots span {
            display: inline-block; width: 5px; height: 5px; margin-right: 4px;
            border-radius: 50%; background: #c9a227; opacity: .35;
            animation: tsu-pulse 1.2s ease-in-out infinite;
          }
          .thinking-dots span:nth-child(2) { animation-delay: .18s; }
          .thinking-dots span:nth-child(3) { animation-delay: .36s; }
          @keyframes tsu-pulse {
            0%, 80%, 100% { opacity: .25; transform: translateY(0); }
            40% { opacity: 1; transform: translateY(-2px); }
          }

          div[data-testid="stChatMessage"] {
            background: #0d2044; border: 1px solid #1e3a5f;
            border-radius: 8px; padding: 8px 12px;
          }
          .stButton > button, .stDownloadButton > button {
            background: #0d2044; border: 1px solid #1e3a5f;
            color: #e8ecf4; border-radius: 7px;
          }
          .stButton > button:hover, .stDownloadButton > button:hover {
            border-color: #c9a227; color: #c9a227;
          }
          .stTextInput input, .stTextArea textarea {
            background: #071020; border: 1px solid #1e3a5f; color: #e8ecf4;
          }

          @media (max-width: 900px) {
            .stat-grid, .subject-grid { grid-template-columns: 1fr; }
            .topbar { display: block; }
            .badge-row { justify-content: flex-start; margin-top: 10px; }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )
