import streamlit as st
import sqlite3
import hashlib
import uuid
import datetime

# =========================================================================
# 1. CONFIGURATION DE LA PAGE ET ENTAILING GRAPHIC (UX/UI STANDARDS)
# =========================================================================
st.set_page_config(page_title="BioMedica Portal - Mission Critical", page_icon="🏥", layout="wide")

# Surcharge CSS pour Navbar, Sidebar moderne et composants d'infrastructure
st.markdown("""
    <style>
    [data-testid="stAppDeployButton"] { display: none !important; }
    [data-testid="stMainMenu"] { display: none !important; }
    .block-container { padding-top: 1rem !important; padding-bottom: 1rem !important; }
    
    /* Top Navbar design */
    .navbar-container {
        background-color: #0e1117;
        padding: 15px;
        border-radius: 10px;
        border-bottom: 2px solid #2e86de;
        margin-bottom: 25px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .badge-l1 { background-color: #2ecc71; color: white; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .badge-l2 { background-color: #f39c12; color: white; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .badge-l3 { background-color: #e74c3c; color: white; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# =========================================================================
# 2. INITIALISATION ET ÉVOLUTION DU SCHÉMA DE BASE DE DONNÉES RELATIONNELLE
# =========================================================================
def init_industrial_db():
    conn = sqlite3.connect("biomedeca_enterprise.db")
    c = conn.cursor()
    
    # Table 1 : Utilisateurs avec Rôles étendus
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, fullname TEXT, password TEXT, role TEXT)''')
    
    # Table 2 : Parc de Machines Médicales Critiques (Ex: Akdital)
    c.execute('''CREATE TABLE IF NOT EXISTS equipment 
                 (id TEXT PRIMARY KEY, name TEXT, hospital TEXT, sector TEXT, status TEXT, critical_level TEXT)''')
    
    # Table 3 : Tickets d'Incidents et Escalation Multiniveau
    c.execute('''CREATE TABLE IF NOT EXISTS tickets 
                 (id TEXT PRIMARY KEY, equipment_id TEXT, creator TEXT, description TEXT, 
                  level TEXT, status TEXT, date_created TEXT, assignment TEXT)''')
    
    # Table 4 : Traçabilité et Registre d'Audits (Interventions Validées)
    c.execute('''CREATE TABLE IF NOT EXISTS audits 
                 (id TEXT PRIMARY KEY, ticket_id TEXT, operator TEXT, action_taken TEXT, 
                  timestamp TEXT, validation_state TEXT)''')
    
    # Insertion de données de démonstration d'usine si la base est neuve
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        # Mots de passe hachés
        h_pass = hashlib.sha256("admin2026".encode()).hexdigest()
        c.execute("INSERT INTO users VALUES ('operateur_akdital', 'Opérateur Clinique Akdital', ?, 'Opérateur')", (h_pass,))
        c.execute("INSERT INTO users VALUES ('ing_salim', 'Ing. Salim (BioMedica L2)', ?, 'Ingénieur')", (h_pass,))
        c.execute("INSERT INTO users VALUES ('fournisseur_siemens', 'Support Expert Siemens (L3)', ?, 'Fournisseur')", (h_pass,))
        
        # Équipements critiques
        c.execute("INSERT INTO equipment VALUES ('IRM-01', 'IRM MAGNETOM Vida 3T', 'Clinique Akdital Meknès', 'Radiologie', 'Opérationnel', 'Critique')", )
        c.execute("INSERT INTO equipment VALUES ('SCAN-02', 'Scanner Somatom Go.Top', 'Clinique Akdital Casa', 'Imagerie Lourde', 'Panne Partielle', 'Élevé')", )
        c.execute("INSERT INTO equipment VALUES ('LINAC-03', 'Accélérateur Linéaire Halcyon', 'Centre Oncologie Meknès', 'Radiothérapie', 'Bloqué', 'Absolute')", )
        
    conn.commit()
    conn.close()

init_industrial_db()

# =========================================================================
# 3. GESTION DU STATE APPLICATIF (SESSION STATE MANAGEMENT)
# =========================================================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_info" not in st.session_state:
    st.session_state.user_info = {"username": "", "fullname": "", "role": "Visiteur"}
if "show_auth" not in st.session_state:
    st.session_state.show_auth = False
if "navigation" not in st.session_state:
    st.session_state.navigation = "🤖 Assistant Virtuel (L1)"
if "chats" not in st.session_state:
    st.session_state.chats = {}
if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def start_new_chat():
    new_id = str(uuid.uuid4())
    st.session_state.chats[new_id] = {"title": "Nouveau Diagnostic", "messages": []}
    st.session_state.current_chat_id = new_id

if not st.session_state.chats:
    start_new_chat()

# =========================================================================
# 4. COMPOSANT RENDER : TOP NAVBAR (CONFORME AUX STANDARDS INTERNATIONAUX)
# =========================================================================
st.markdown(f"""
    <div class="navbar-container">
        <div style="display: flex; align-items: center; gap: 15px;">
            <span style="font-size: 24px;">🏥</span>
            <span style="font-size: 20px; font-weight: bold; color: white;">BioMedica Maroc Enterprise Platfrom</span>
        </div>
        <div style="display: flex; gap: 20px; align-items: center;">
            <span style="color: #b2bec3;">Rôle Actuel : </span>
            <span class="{"badge-l1" if st.session_state.user_info['role']=='Visiteur' else "badge-l2" if st.session_state.user_info['role']=='Opérateur' else "badge-l3"}">
                {st.session_state.user_info['role'].upper()}
            </span>
            <span style="color: white; font-weight: bold;">{st.session_state.user_info['fullname'] if st.session_state.logged_in else "Session Publique"}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# =========================================================================
# 5. COMPOSANT RENDER : BARRE LATÉRALE DE ROUTAGE ET NAVIGATION (SIDEBAR)
# =========================================================================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/6831/6831002.png", width=80)
    st.markdown("### Écrans de Contrôle")
    
    # Système de routage par boutons radios encapsulés
    menu_options = ["🤖 Assistant Virtuel (L1)", "📋 Centre d'Incidents (L2)", "🏢 Escalation Constructeurs (L3)", "📊 État du Parc Radiologie"]
    st.session_state.navigation = st.radio("Navigation principale", menu_options, label_visibility="collapsed")
    
    st.markdown("---")
    if st.session_state.logged_in:
        if st.button("🚪 Quitter le Portail", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_info = {"username": "", "fullname": "", "role": "Visiteur"}
            st.rerun()
    else:
        if st.button("🔑 Connexion Authentifiée", use_container_width=True, type="primary"):
            st.session_state.show_auth = True
            st.rerun()

# =========================================================================
# INTERFACE EXCLUSIVE : FORMULAIRE ET SÉCURISATION D'ACCÈS
# =========================================================================
if st.session_state.show_auth and not st.session_state.logged_in:
    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        st.subheader("🔐 Authentification Système Centralisé")
        u_input = st.text_input("Identifiant Réseau")
        p_input = st.text_input("Clé d'accès", type="password")
        role_select = st.selectbox("Périmètre d'accréditation", ["Opérateur", "Ingénieur", "Fournisseur"])
        
        if st.button("Valider la connexion", use_container_width=True, type="primary"):
            conn = sqlite3.connect("biomedeca_enterprise.db")
            c = conn.cursor()
            c.execute("SELECT fullname, password, role FROM users WHERE username=? AND role=?", (u_input, role_select))
            user = c.fetchone()
            conn.close()
            
            if user and user[1] == hash_password(p_input):
                st.session_state.logged_in = True
                st.session_state.user_info = {"username": u_input, "fullname": user[0], "role": user[2]}
                st.session_state.show_auth = False
                st.rerun()
            else:
                st.error("Accréditation refusée ou mot de passe non valide.")
        if st.button("Retour", use_container_width=True):
            st.session_state.show_auth = False
            st.rerun()

# =========================================================================
# MODULES APPLICATIFS SELON LE ROUTAGE DE LA NAVIGATION
# =========================================================================
else:
    # ---------------------------------------------------------------------
    # MODULE L1 : SUPPORT AUTOMATISÉ (CHATBOT METIER)
    # ---------------------------------------------------------------------
    if st.session_state.navigation == "🤖 Assistant Virtuel (L1)":
        st.subheader("🤖 Niveau 1 : Analyse Sémantique et Triage Automatisé")
        st.caption("Prise en charge instantanée 24h/24 des alertes consoles de radiologie")
        
        # Récupération de la discussion active
        active_chat = st.session_state.chats[st.session_state.current_chat_id]
        
        # Zone d'affichage des messages
        for msg in active_chat["messages"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                
        # Saisie opérateur
        if prompt := st.chat_input("Ex: Alerte code E101 sur IRM Clinique Akdital"):
            active_chat["messages"].append({"role": "user", "content": prompt})
            
            # Algorithme local de traitement des anomalies critiques
            cleaned = prompt.lower()
            if "e101" in cleaned:
                reply = """### 💧 Défaillance du Circuit Cryogénique / Thermique (E101)
                **Analyse L1 :** Augmentation anormale de la pression de l'hélium gazeux.
                **Protocole Immédiat :** 1. Relever le niveau du manomètre du compresseur froid.
                2. Vérifier si le disjoncteur du groupe froid extérieur (Chiller) a sauté."""
            elif "f20" in cleaned or "e400" in cleaned:
                reply = """### 📡 Erreur de Liaison Réseau DICOM / PACS (F20 / E400)
                **Analyse L1 :** Rupture du canal de communication vers le serveur de stockage.
                **Protocole Immédiat :** Executez un 'ping' depuis la console vers l'IP PACS. Verifiez le commutateur de salle."""
            else:
                reply = """**Analyse L1 :** Requête enregistrée. Les filtres sémantiques standards n'ont pas isolé de solution immédiate en base de connaissances de niveau 1."""
                
            active_chat["messages"].append({"role": "assistant", "content": reply})
            st.rerun()
            
        # BLOC DE SÉCURITÉ : Déclenchement manuel de l'escalation vers Niveau 2 en cas de blocage
        st.markdown("---")
        st.markdown("#### ⚠️ Le problème persiste malgré les directives L1 ?")
        col_esc1, col_esc2 = st.columns([2, 1])
        with col_esc1:
            eq_id_target = st.selectbox("Sélectionner l'équipement en anomalie", ["IRM-01", "SCAN-02", "LINAC-03"])
            desc_incident = st.text_area("Description du blocage technique rencontré sur site :")
        with col_esc2:
            st.markdown("<br><br>", unsafe_allow_html=True)
            if st.button("🚨 Déclencher Escalation L2 (Ingénieur)", type="primary", use_container_width=True):
                if desc_incident:
                    t_id = f"TK-{str(uuid.uuid4())[:8].upper()}"
                    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                    
                    conn = sqlite3.connect("biomedeca_enterprise.db")
                    c = conn.cursor()
                    c.execute("INSERT INTO tickets VALUES (?, ?, ?, ?, 'Niveau 2', 'Ouvert', ?, 'Équipe Ingénieurs BioMedica')",
                              (t_id, eq_id_target, st.session_state.user_info['fullname'], desc_incident, now))
                    conn.commit()
                    conn.close()
                    st.success(f"Incident tracé sous la référence {t_id}. Notification de niveau 2 transmise aux ingénieurs responsables.")
                else:
                    st.warning("Veuillez renseigner les détails du blocage technique avant l'escalation.")

    # ---------------------------------------------------------------------
    # MODULE L2 : CENTRE D'INCIDENTS (ESPACE INGENIEURS RESPONSABLES)
    # ---------------------------------------------------------------------
    elif st.session_state.navigation == "📋 Centre d'Incidents (L2)":
        st.subheader("📋 Niveau 2 : Interface de Supervision et Résolution Ingénieurs")
        
        if st.session_state.user_info['role'] not in ["Ingénieur", "Fournisseur"]:
            st.warning("🔒 Accès restreint. Seuls les ingénieurs responsables de BioMedica Maroc disposent des habilitations nécessaires pour gérer ce volet.")
        else:
            conn = sqlite3.connect("biomedeca_enterprise.db")
            c = conn.cursor()
            c.execute("""SELECT tickets.id, equipment.name, equipment.hospital, tickets.creator, tickets.description, tickets.status, tickets.level 
                         FROM tickets JOIN equipment ON tickets.equipment_id = equipment.id WHERE tickets.level = 'Niveau 2'""")
            opened_tickets = c.fetchall()
            conn.close()
            
            if not opened_tickets:
                st.info("Excellent. Aucun incident critique n'est en attente de traitement au Niveau 2.")
            else:
                for tk in opened_tickets:
                    with st.expander(f"🔴 ID: {tk[0]} | {tk[1]} - {tk[2]} (Statut : {tk[5]})"):
                        st.markdown(f"**Déclaré par :** {tk[3]}")
                        st.markdown(f"**Description du blocage :** {tk[4]}")
                        
                        st.markdown("---")
                        st.markdown("#### Formulaire d'Action de Maintenance et Traçabilité")
                        act_taken = st.text_input("Rapport d'intervention (Actions réalisées sur l'équipement) :", key=f"act_{tk[0]}")
                        
                        col_bt1, col_bt2 = st.columns(2)
                        with col_bt1:
                            if st.button("✅ Valider et Clôturer l'Incident", key=f"close_{tk[0]}", use_container_width=True):
                                if act_taken:
                                    now_ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                                    conn = sqlite3.connect("biomedeca_enterprise.db")
                                    c = conn.cursor()
                                    # Mise à jour du ticket
                                    c.execute("UPDATE tickets SET status = 'Résolu' WHERE id = ?", (tk[0],))
                                    # Écriture dans le registre d'audit pour traçabilité complète
                                    c.execute("INSERT INTO audits VALUES (?, ?, ?, ?, ?, 'Validé par Ingénieur')",
                                              (f"AUD-{str(uuid.uuid4())[:5].upper()}", tk[0], st.session_state.user_info['fullname'], act_taken, now_ts))
                                    conn.commit()
                                    conn.close()
                                    st.success("Intervention consignée avec succès. Registre d'audit mis à jour.")
                                    st.rerun()
                                else:
                                    st.warning("Un rapport écrit est requis pour valider une intervention.")
                        with col_bt2:
                            if st.button("⚠️ Échec Résolution : Escalader au Niveau 3 (Constructeur)", key=f"esc3_{tk[0]}", use_container_width=True):
                                conn = sqlite3.connect("biomedeca_enterprise.db")
                                c = conn.cursor()
                                c.execute("UPDATE tickets SET level = 'Niveau 3', assignment = 'Support Expert Constructeur' WHERE id = ?", (tk[0],))
                                conn.commit()
                                conn.close()
                                st.error("Incident escaladé au Niveau 3. Transfert du dossier aux équipes de support du constructeur.")
                                st.rerun()

    # ---------------------------------------------------------------------
    # MODULE L3 : ESCALATION CONSTRUCTEURS ET EXPERTS TECHNIQUES
    # ---------------------------------------------------------------------
    elif st.session_state.navigation == "🏢 Escalation Constructeurs (L3)":
        st.subheader("🏢 Niveau 3 : Canal de Liaison Direct - Experts & Fournisseurs Usine")
        
        if st.session_state.user_info['role'] != "Fournisseur":
            st.warning("🔒 Accès hautement sécurisé. Cet espace est réservé exclusivement aux experts techniques des constructeurs (Siemens, GE, Philips) pour traiter les blocages d'infrastructure système critiques.")
        else:
            conn = sqlite3.connect("biomedeca_enterprise.db")
            c = conn.cursor()
            c.execute("""SELECT tickets.id, equipment.name, equipment.hospital, tickets.description, tickets.status 
                         FROM tickets JOIN equipment ON tickets.equipment_id = equipment.id WHERE tickets.level = 'Niveau 3'""")
            l3_tickets = c.fetchall()
            conn.close()
            
            if not l3_tickets:
                st.info("Aucun blocage usine en attente au Niveau 3.")
            else:
                for tk3 in l3_tickets:
                    st.error(f"🚨 BLOCAGE CRITIQUE CONSTRUCTEUR EN COURS SUR : {tk3[1]} ({tk3[2]})")
                    st.markdown(f"**Dossier d'Incident :** {tk3[3]}")
                    
                    expert_note = st.text_area("Directive d'ingénierie avancée / Remplacement de pièce détachée usine :", key=f"exp_{tk3[0]}")
                    if st.button("Déployer la solution usine et forcer la réhabilitation", key=f"force_{tk3[0]}"):
                        if expert_note:
                            now_ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                            conn = sqlite3.connect("biomedeca_enterprise.db")
                            c = conn.cursor()
                            c.execute("UPDATE tickets SET status = 'Résolu par Constructeur', level = 'Clos' WHERE id = ?", (tk3[0],))
                            c.execute("INSERT INTO audits VALUES (?, ?, ?, ?, ?, 'Clôture Forcée Usine - Remplacement effectué')",
                                      (f"AUD-{str(uuid.uuid4())[:5].upper()}", tk3[0], st.session_state.user_info['fullname'], expert_note, now_ts))
                            conn.commit()
                            conn.close()
                            st.success("Système réhabilité. Clôture de l'incident validée à l'échelle internationale.")
                            st.rerun()

    # ---------------------------------------------------------------------
    # MODULE COMPLÉMENTAIRE : ÉTAT DU PARC ET TRAÇABILITÉ COMPLÈTE
    # ---------------------------------------------------------------------
    elif st.session_state.navigation == "📊 État du Parc Radiologie":
        st.subheader("📊 Supervision Générale du Parc et Traçabilité Réglementaire")
        
        tab_parc, tab_audit = st.tabs(["🏥 Inventaire des Équipements Critiques", "📜 Registre d'Audit Immuable (Trace des Actions)"])
        
        with tab_parc:
            conn = sqlite3.connect("biomedeca_enterprise.db")
            c = conn.cursor()
            c.execute("SELECT * FROM equipment")
            equipments = c.fetchall()
            conn.close()
            
            for eq in equipments:
                col_e1, col_e2, col_e3 = st.columns(3)
                with col_e1:
                    st.markdown(f"**Appareil :** {eq[1]}")
                with col_e2:
                    st.markdown(f"**Établissement :** {eq[2]}")
                with col_e3:
                    # Couleur du statut
                    if eq[4] == "Opérationnel":
                        st.success(f"🟢 {eq[4]} (Criticité : {eq[5]})")
                    else:
                        st.warning(f"🟡 {eq[4]} (Criticité : {eq[5]})")
                st.markdown("---")
                
        with tab_audit:
            st.caption("Registre officiel d'audit des actions de maintenance pour conformité hospitalière (Traçabilité complète)")
            conn = sqlite3.connect("biomedeca_enterprise.db")
            c = conn.cursor()
            c.execute("SELECT * FROM audits")
            audits_data = c.fetchall()
            conn.close()
            
            if not audits_data:
                st.info("Aucune intervention n'a encore fait l'objet d'une validation signée numériquement.")
            else:
                for aud in audits_data:
                    st.text_area(
                        label=f"🕒 Horodatage : {aud[4]} | Opérateur : {aud[2]} | État : {aud[5]}",
                        value=f"ID Traçabilité : {aud[0]}\nRéférence Incident : {aud[1]}\nAction Réalisée : {aud[3]}",
                        height=100,
                        disabled=True
                    )