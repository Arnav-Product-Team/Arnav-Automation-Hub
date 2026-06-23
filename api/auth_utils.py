import streamlit as st

# ─── Dummy Credentials ────────────────────────────────────────────────────────
# Single hard-coded demo account — no external DB required.
DUMMY_USERNAME = "ArnavAggarwal"
DUMMY_PASSWORD = "30September"


class _DummyUser:
    """Mimics a minimal Supabase-style user object."""
    def __init__(self, username: str):
        self.email = username          # home.py uses .email for display
        self.id    = "dummy-user-001"


def is_valid_domain(email: str) -> bool:
    """Always returns True for the dummy auth — no domain restriction."""
    return True


def check_auth():
    """
    Checks if the user is authenticated.
    If not, stops execution and shows a professional Restricted Access message.
    If authenticated, renders the System Logout button in the sidebar.
    """
    if "user" not in st.session_state or st.session_state.user is None:
        st.markdown("""
            <style>
            .restricted-container {
                background-color: #161B22;
                border: 2px solid #C5A059;
                border-radius: 15px;
                padding: 3rem;
                text-align: center;
                margin-top: 5rem;
                box-shadow: 0 10px 30px rgba(0,0,0,0.5);
            }
            .restricted-icon {
                font-size: 5rem;
                color: #C5A059;
            }
            .restricted-title {
                color: #C5A059;
                font-family: 'IBM Plex Sans', sans-serif;
                font-weight: 700;
                margin-top: 1rem;
            }
            </style>
            <div class="restricted-container">
                <div class="restricted-icon">🔒</div>
                <h1 class="restricted-title">ACCESS RESTRICTED</h1>
                <p style="color: #FFFFFF; font-size: 1.2rem;">Please log in via the Home page to access this technical tool.</p>
            </div>
        """, unsafe_allow_html=True)
        st.stop()
    else:
        # Show logout button in sidebar on every protected page
        if st.sidebar.button("System Logout", use_container_width=True):
            logout_user()


def get_current_user():
    return st.session_state.get("user")


def login_user(username: str, password: str):
    """Validates against the single dummy credential pair."""
    if username == DUMMY_USERNAME and password == DUMMY_PASSWORD:
        st.session_state.user = _DummyUser(username)
        return True, "Login successful!"
    return False, "Invalid username or password."



def logout_user():
    st.session_state.user = None
    st.rerun()
