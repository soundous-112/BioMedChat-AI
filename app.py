import streamlit as st
import sqlite3
import hashlib
import uuid

# 1. Configuration de la page
st.set_page_config(page_title="BioMedeca AI", page_icon="🧬", layout="wide")

# HACK CSS CIBLÉ : On cache UNIQUEMENT Deploy et les 3 points, la flèche latérale reste visible !
st.markdown("""
    <style>
    /* Masquer uniquement le bouton Deploy */
    [data-testid="stAppDeployButton"] {
        display: none !important;
    }
    /* Masquer uniquement le menu des 3 points */
    [data-testid="stMainMenu"] {
        display: none !important;
    }
    /* Ajustement de la marge supérieure */
    .block-container {
        padding-top: 2rem !important;
    }
    </style>
    """, unsafe_allow_html=True)

# 2. Initialisation de la Base de Données
def init_db():
    conn = sqlite3.connect("biomedeca.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, fullname TEXT, password TEXT)''')
    
    # Compte ingénieur de test par défaut
    c.execute("SELECT * FROM users WHERE username='amine_tech'")
    if not c.fetchone():
        hashed_password = hashlib.sha256("biomed2026".encode()).hexdigest()
        c.execute("INSERT INTO users VALUES ('amine_tech', 'Ing. Amine Rachidi (Rabat/Casa)', ?)", (hashed_password,))
    conn.commit()
    conn.close()

init_db()

# 3. Initialisation du Session State pour l'Architecture Multi-Chat
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_info" not in st.session_state:
    st.session_state.user_info = {"username": "", "fullname": ""}
if "show_auth" not in st.session_state:
    st.session_state.show_auth = False

# Structure type ChatGPT/Gemini
if "chats" not in st.session_state:
    st.session_state.chats = {}
if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def start_new_chat():
    new_id = str(uuid.uuid4())
    st.session_state.chats[new_id] = {
        "title": "Nouvelle Discussion",
        "messages": []
    }
    st.session_state.current_chat_id = new_id

# S'assurer d'avoir toujours une discussion active
if not st.session_state.chats:
    start_new_chat()
if st.session_state.current_chat_id not in st.session_state.chats:
    st.session_state.current_chat_id = list(st.session_state.chats.keys())[0]


# =========================================================================
# INTERFACE B : ÉCRAN DÉDIÉ À L'AUTHENTIFICATION (LOGIN / SIGN UP)
# =========================================================================
if st.session_state.show_auth and not st.session_state.logged_in:
    st.markdown("<br><br>", unsafe_allow_html=True)
    col_space1, col_form, col_space2 = st.columns([1, 2, 1])
    
    with col_form:
        st.markdown("<h2 style='text-align: center;'>🔒 Portail d'Accès BioMedeca</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #b2bec3;'>Veuillez vous connecter ou créer un compte pour accéder à l'espace de maintenance</p>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔑 Se Connecter", "📝 Créer un Compte (Sign Up)"])
        
        with tab1:
            u_login = st.text_input("Identifiant unique", key="login_u")
            p_login = st.text_input("Mot de passe", type="password", key="login_p")
            if st.button("Se connecter", use_container_width=True):
                conn = sqlite3.connect("biomedeca.db")
                c = conn.cursor()
                c.execute("SELECT fullname, password FROM users WHERE username=?", (u_login,))
                user = c.fetchone()
                conn.close()
                
                if user and user[1] == hash_password(p_login):
                    st.session_state.logged_in = True
                    st.session_state.user_info = {"username": u_login, "fullname": user[0]}
                    st.session_state.show_auth = False
                    st.session_state.chats = {}
                    start_new_chat()
                    st.rerun()
                else:
                    st.error("Identifiant ou mot de passe incorrect.")
                    
        with tab2:
            r_user = st.text_input("Créer un Identifiant", key="reg_u")
            r_name = st.text_input("Nom complet (ex: Ing. Soundous)", key="reg_n")
            r_pass = st.text_input("Créer un Mot de passe", type="password", key="reg_p")
            
            if st.button("Créer mon compte & Ouvrir ma session", use_container_width=True):
                if r_user and r_name and r_pass:
                    try:
                        conn = sqlite3.connect("biomedeca.db")
                        c = conn.cursor()
                        c.execute("INSERT INTO users VALUES (?, ?, ?)", (r_user, r_name, hash_password(r_pass)))
                        conn.commit()
                        conn.close()
                        
                        st.session_state.logged_in = True
                        st.session_state.user_info = {"username": r_user, "fullname": r_name}
                        st.session_state.show_auth = False
                        st.session_state.chats = {}
                        start_new_chat()
                        st.rerun()
                        
                    except sqlite3.IntegrityError:
                        st.error("Cet identifiant est déjà utilisé.")
                else:
                    st.warning("Veuillez remplir tous les champs.")
                    
        if st.button("⬅️ Annuler et retourner au menu public", use_container_width=True):
            st.session_state.show_auth = False
            st.rerun()


# =========================================================================
# INTERFACE A & C : L'ESPACE DE CHAT
# =========================================================================
else:
    # --- TOP BAR ---
    col_title, col_action_top = st.columns([3.5, 1.5])
    
    with col_title:
        st.markdown("# 🧬 Assistant Virtuel <span style='color:#2e86de;'>BioMedChat</span>", unsafe_allow_html=True)

    with col_action_top:
        if st.session_state.logged_in:
            if st.button("🚪 Déconnexion", use_container_width=True, type="secondary"):
                st.session_state.logged_in = False
                st.session_state.user_info = {"username": "", "fullname": ""}
                st.session_state.chats = {}
                start_new_chat()
                st.rerun()
        else:
            if st.button("🔑 Connexion / Inscription", use_container_width=True, type="primary"):
                st.session_state.show_auth = True
                st.rerun()

    st.markdown("---")

    # --- BARRE LATÉRALE ---
    with st.sidebar:
        st.subheader("BioMedeca AI")
        st.caption("Réseau de Maintenance National")
        st.markdown("---")
        
        if st.button("➕ Nouvelle Discussion", use_container_width=True):
            start_new_chat()
            st.rerun()
            
        st.markdown("---")
        
        if st.session_state.logged_in:
            st.info(f"👨‍💻 {st.session_state.user_info['fullname']}")
            
            st.markdown("### 📜 DISCUSSIONS RÉCENTES")
            for chat_id, chat_data in st.session_state.chats.items():
                is_current = (chat_id == st.session_state.current_chat_id)
                btn_label = f"💬 {chat_data['title']}"
                
                if st.button(btn_label, key=f"sidebar_chat_{chat_id}", use_container_width=True, type="primary" if is_current else "secondary"):
                    st.session_state.current_chat_id = chat_id
                    st.rerun()
        else:
            st.warning("👤 Mode Visiteur Actif")
            
        st.markdown("---")
        st.markdown("### 📊 Spécifications Système")
        if st.session_state.logged_in:
            st.markdown("* **Base de Données :** SQLite3 Relational")
            st.markdown("* **Sécurité :** Hachage SHA-256")
            st.success("🟢 Connecté au Réseau SAV")
        else:
            st.markdown("* **Modèle Core :** Gemini-1.5-Flash Pro")
            st.success("🟢 Serveur Opérationnel")

    # --- ZONE DE RENDU DE LA DISCUSSION ACTIVE ---
    active_chat = st.session_state.chats[st.session_state.current_chat_id]
    messages_to_show = active_chat["messages"]

    if not messages_to_show:
        current_user = st.session_state.user_info["fullname"] if st.session_state.logged_in else "Visiteur"
        st.markdown(f"<h2 style='text-align: center; margin-top: 10%; color: #b2bec3;'>À vous la parole, {current_user}</h2>", unsafe_allow_html=True)

    for msg in messages_to_show:
        if msg["role"] == "user":
            user_title = f"👨‍💻 {st.session_state.user_info['fullname']}" if st.session_state.logged_in else "👤 Visiteur"
            with st.chat_message("user"):
                st.markdown(f"**{user_title} :** {msg['content']}")
        else:
            with st.chat_message("assistant"):
                st.markdown("**🤖 Système Expert BioMedChat :**")
                st.markdown(msg["content"])

    # --- ZONE DE SAISIE ---
    input_placeholder = "Saisissez un code erreur (ex: E101, F20, E400)..."
    if prompt := st.chat_input(input_placeholder):
        messages_to_show.append({"role": "user", "content": prompt})
        
        if active_chat["title"] == "Nouvelle Discussion":
            active_chat["title"] = prompt[:22] + "..." if len(prompt) > 22 else prompt
            
        cleaned_prompt = prompt.strip().lower()
        if "e101" in cleaned_prompt:
            reply = "### 💧 RAPPORT : Défaut du Système de Refroidissement (Code E101)\n\n#### ⚙️ Actions :\n1. Vérifier le manomètre.\n2. Nettoyer les filtres de condensation."
        elif "f20" in cleaned_prompt or "e400" in cleaned_prompt:
            reply = f"### 🔍 ANALYSE DE LA PANNE : \"{prompt.upper()}\"\n\n#### 📝 Recommandations :\n1. Effectuer un **Cold Reset**.\n2. Vérifier les câbles RJ45."
        else:
            reply = f"### 🤖 Analyse Automatique : \"{prompt}\"\n\n1. Redémarrer le module médical.\n2. Contrôler les fusibles."

        messages_to_show.append({"role": "assistant", "content": reply})
        st.rerun()