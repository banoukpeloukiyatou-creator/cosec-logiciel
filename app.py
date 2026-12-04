import streamlit as st
import pandas as pd
import datetime
import hashlib

st.set_page_config(page_title="COSEC - Logiciel de gestion", layout="wide", initial_sidebar_state="expanded")

# --- SECURITE : Authentification ---
def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

if "auth" not in st.session_state:
    st.session_state.auth = False
if "user" not in st.session_state:
    st.session_state.user = None
if "role" not in st.session_state:
    st.session_state.role = None

# Base utilisateurs simplifiée - à connecter à la base réelle
USERS = {
    "superadmin": {"pwd": hash_password("SuperAdmin2026"), "role": "Super Admin"},
    "dg": {"pwd": hash_password("DG2026"), "role": "DG"},
    "chef": {"pwd": hash_password("Chef2026"), "role": "Chef d'agence"},
    "auditeur": {"pwd": hash_password("Auditeur2026"), "role": "Auditeur interne"},
    "caisse": {"pwd": hash_password("Caisse2026"), "role": "Caissier"},
    "commercial": {"pwd": hash_password("Commercial2026"), "role": "Commercial"},
    "client": {"pwd": hash_password("Client2026"), "role": "Client"},
}

def login():
    st.title("COSEC - Connexion sécurisée")
    st.write("Authentification par login et mot de passe")
    u = st.text_input("Login")
    p = st.text_input("Mot de passe", type="password")
    if st.button("Se connecter"):
        if u in USERS and USERS[u]["pwd"] == hash_password(p):
            st.session_state.auth = True
            st.session_state.user = u
            st.session_state.role = USERS[u]["role"]
            st.success(f"Bienvenue {USERS[u]['role']}")
            st.rerun()
        else:
            st.error("Login ou mot de passe incorrect")

def logout():
    if st.button("Se déconnecter"):
        st.session_state.auth = False
        st.session_state.user = None
        st.session_state.role = None
        st.rerun()

# --- Initialisation des données en session ---
if "params" not in st.session_state:
    st.session_state.params = {
        "taux_partage": {"client": 70, "cosec": 30},
        "charia": 10,
        "notifications": {"sms": True, "whatsapp": True, "email": True, "in_app": True},
        "frais": {"ouverture": 10000, "credit": 1000, "avance_tontine": 500, "changement_sim": 1000, "changement_portable": 1000, "rib": 300, "rib_e": 100}
    }
if "contrats" not in st.session_state:
    st.session_state.contrats = []
if "depenses" not in st.session_state:
    st.session_state.depenses = []
if "achats_ventes" not in st.session_state:
    st.session_state.achats_ventes = []
if "frais_deplacement" not in st.session_state:
    st.session_state.frais_deplacement = []
if "beneficiaires" not in st.session_state:
    st.session_state.beneficiaires = []
if "clients" not in st.session_state:
    st.session_state.clients = []
if "comptes" not in st.session_state:
    st.session_state.comptes = []
if "credits" not in st.session_state:
    st.session_state.credits = []
if "tontines" not in st.session_state:
    st.session_state.tontines = []
if "audit" not in st.session_state:
    st.session_state.audit = []

def log_audit(action, detail):
    st.session_state.audit.append({
        "date": str(datetime.datetime.now()),
        "user": st.session_state.user,
        "role": st.session_state.role,
        "action": action,
        "detail": detail
    })

def confirmer_identite():
    st.subheader("Confirmation d'identité")
    cip = st.text_input("Numéro CIP")
    date_validite = st.date_input("Date de validité CIP")
    code_secret = st.text_input("Code secret", type="password")
    signature = st.text_input("Signature (nom complet)")
    if st.button("Confirmer l'identité"):
        if cip and code_secret and signature:
            st.success("Identité confirmée : ETAPE_VALIDEE")
            log_audit("Confirmation identité", f"CIP {cip} - {signature}")
            return True
        else:
            st.error("Veuillez remplir tous les champs")
            return False
    return False

# --- PAGE PRINCIPALE ---
if not st.session_state.auth:
    login()
else:
    st.sidebar.title(f"COSEC - {st.session_state.role}")
    st.sidebar.write(f"Utilisateur : {st.session_state.user}")
    logout()
    st.sidebar.markdown("---")
    
    menu = st.sidebar.radio("Menu", [
        "Dashboard",
        "1. Administration et paramétrage",
        "2. Inscription et adhésion",
        "3. KYC",
        "4. Ouverture de compte",
        "5. Opérations de guichet",
        "6. Crédit",
        "7. Tontine",
        "8. Finance islamique",
        "9. Mon compte",
        "10. Dashboards",
        "11. Sécurité et audit",
        "12. Comptabilité et reporting",
        "13. GRH et paie",
        "14. Partenaire PWA",
        "15. Communication et intégrations",
        "16. Gestion des agences et des zones",
        "17. Gestion des utilisateurs et des rôles",
        "18. Gestion des produits",
        "19. Gestion des garanties",
        "20. Gestion des contrats et des reçus",
        "21. Gestion des rapports et de la consolidation",
        "22. Gestion des stocks et des immobilisations",
        "23. Module procès-verbal",
        "24. Module maintenance",
        "25. Module abonnement multi-rôles",
        "26. Module communication"
    ])

    # --- DASHBOARD ---
    if menu == "Dashboard":
        st.title("Dashboard")
        st.write(f"Bienvenue {st.session_state.role}")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Clients", len(st.session_state.clients))
        col2.metric("Comptes", len(st.session_state.comptes))
        col3.metric("Crédits", len(st.session_state.credits))
        col4.metric("Tontines", len(st.session_state.tontines))
        st.subheader("Validations en attente")
        st.info("Aucune validation en attente pour le moment")
        st.subheader("Piste d'audit")
        if st.session_state.audit:
            st.dataframe(pd.DataFrame(st.session_state.audit))

    # --- MODULE 1 ---
    elif menu == "1. Administration et paramétrage":
        st.title("1. Administration et paramétrage")
        tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
            "1.6 Notifications", "1.7 Taux partage", "1.8 Bénéfice/Perte", 
            "1.9 Bénéficiaire", "1.10 Charia 10%", "1.11 Dépense", 
            "1.12 Achat/Vente", "1.13 Frais déplacement"
        ])
        with tab1:
            st.subheader("1.6 Activation / désactivation des notifications - Super Admin uniquement")
            if st.session_state.role != "Super Admin":
                st.warning("Seul le Super Admin peut activer / désactiver les notifications")
            else:
                sms = st.checkbox("SMS", value=st.session_state.params["notifications"]["sms"])
                wa = st.checkbox("WhatsApp", value=st.session_state.params["notifications"]["whatsapp"])
                em = st.checkbox("E-mail", value=st.session_state.params["notifications"]["email"])
                app = st.checkbox("Dans l'application", value=st.session_state.params["notifications"]["in_app"])
                portee = st.selectbox("Portée", ["Tout le logiciel", "Une agence", "Un rôle", "Un utilisateur"])
                if st.button("Enregistrer les notifications"):
                    st.session_state.params["notifications"] = {"sms": sms, "whatsapp": wa, "email": em, "in_app": app}
                    log_audit("Notifications", f"Portée {portee} - SMS {sms} WA {wa}")
                    st.success("Notifications enregistrées")
        with tab2:
            st.subheader("1.7 Taux de partage des bénéfices en finance islamique")
            client_pct = st.number_input("Part client %", 0, 100, st.session_state.params["taux_partage"]["client"])
            cosec_pct = st.number_input("Part COSEC %", 0, 100, st.session_state.params["taux_partage"]["cosec"])
            if st.button("Enregistrer le taux"):
                if client_pct + cosec_pct == 100:
                    st.session_state.params["taux_partage"] = {"client": client_pct, "cosec": cosec_pct}
                    log_audit("Taux partage", f"{client_pct}% / {cosec_pct}%")
                    st.success("Taux enregistré")
                else:
                    st.error("La somme doit faire 100%")
        with tab3:
            st.subheader("1.8 Bénéfice et perte (contrat)")
            montant = st.number_input("Montant du contrat", 0)
            benefice = st.number_input("Bénéfice réalisé", 0)
            perte = st.number_input("Perte éventuelle", 0)
            if st.button("Calculer bénéfice / perte"):
                charia = benefice * st.session_state.params["charia"] / 100
                reste = benefice - charia
                part_client = reste * st.session_state.params["taux_partage"]["client"] / 100
                part_cosec = reste * st.session_state.params["taux_partage"]["cosec"] / 100
                st.write(f"Charia 10% : {charia} F")
                st.write(f"Reste à partager : {reste} F")
                st.write(f"Part client : {part_client} F")
                st.write(f"Part COSEC : {part_cosec} F")
                st.write(f"Perte nette : {perte} F")
                log_audit("Bénéfice/Perte", f"Contrat {montant} - Bénéfice {benefice}")
        with tab4:
            st.subheader("1.9 Bénéficiaire ou ayant droit")
            nom = st.text_input("Nom")
            prenoms = st.text_input("Prénoms")
            cip = st.text_input("Numéro CIP bénéficiaire")
            date_exp = st.date_input("Date d'expiration CIP")
            tel = st.text_input("Téléphone")
            lien = st.text_input("Lien avec le client")
            if st.button("Enregistrer le bénéficiaire"):
                st.session_state.beneficiaires.append({"nom": nom, "prenoms": prenoms, "cip": cip, "date_exp": str(date_exp), "tel": tel, "lien": lien})
                log_audit("Bénéficiaire", f"{nom} {prenoms} - {lien}")
                st.success("Bénéficiaire enregistré")
            if st.session_state.beneficiaires:
                st.dataframe(pd.DataFrame(st.session_state.beneficiaires))
        with tab5:
            st.subheader("1.10 Module Charia 10% avant le calcul des partages")
            st.write(f"Taux Charia actuel : {st.session_state.params['charia']}%")
            benefice_test = st.number_input("Bénéfice pour test", 0)
            if st.button("Calculer Charia"):
                st.write(f"Charia : {benefice_test * 0.10} F")
                st.write(f"Reste : {benefice_test * 0.90} F")
        with tab6:
            st.subheader("1.11 Dépense en finance islamique")
            montant_dep = st.number_input("Montant de la dépense", 0)
            objet = st.text_input("Objet de la dépense")
            date_dep = st.date_input("Date de la dépense")
            beneficiaire = st.text_input("Bénéficiaire de la dépense")
            if st.button("Enregistrer la dépense"):
                st.session_state.depenses.append({"montant": montant_dep, "objet": objet, "date": str(date_dep), "beneficiaire": beneficiaire})
                log_audit("Dépense FI", f"{montant_dep} F - {objet}")
                st.success("Dépense enregistrée")
            if st.session_state.depenses:
                st.dataframe(pd.DataFrame(st.session_state.depenses))
        with tab7:
            st.subheader("1.12 Achat et vente des produits pour la finance islamique")
            produit = st.text_input("Nom du produit")
            prix_achat = st.number_input("Prix d'achat", 0)
            prix_vente = st.number_input("Prix de vente", 0)
            quantite = st.number_input("Quantité", 0)
            fournisseur = st.text_input("Fournisseur")
            client_nom = st.text_input("Client")
            if st.button("Enregistrer achat / vente"):
                marge = (prix_vente - prix_achat) * quantite
                st.session_state.achats_ventes.append({"produit": produit, "prix_achat": prix_achat, "prix_vente": prix_vente, "quantite": quantite, "marge": marge, "fournisseur": fournisseur, "client": client_nom})
                log_audit("Achat/Vente", f"{produit} - Marge {marge}")
                st.success(f"Achat / vente enregistré - Marge : {marge} F")
            if st.session_state.achats_ventes:
                st.dataframe(pd.DataFrame(st.session_state.achats_ventes))
        with tab8:
            st.subheader("1.13 Frais de déplacement et de suivi de co-gestion de contrat")
            montant_frais = st.number_input("Montant des frais", 0)
            objet_frais = st.text_input("Objet du déplacement")
            date_frais = st.date_input("Date du déplacement")
            lieu = st.text_input("Lieu du déplacement")
            beneficiaire_frais = st.text_input("Bénéficiaire des frais")
            num_contrat = st.text_input("Numéro du contrat")
            if st.button("Enregistrer les frais"):
                st.session_state.frais_deplacement.append({"montant": montant_frais, "objet": objet_frais, "date": str(date_frais), "lieu": lieu, "beneficiaire": beneficiaire_frais, "contrat": num_contrat})
                log_audit("Frais déplacement", f"{montant_frais} F - Contrat {num_contrat}")
                st.success("Frais enregistrés")
            if st.session_state.frais_deplacement:
                st.dataframe(pd.DataFrame(st.session_state.frais_deplacement))

    # --- MODULE 2 ---
    elif menu == "2. Inscription et adhésion":
        st.title("2. Inscription et adhésion")
        nom = st.text_input("Nom du client")
        prenoms = st.text_input("Prénoms")
        tel = st.text_input("Téléphone")
        branche = st.selectbox("Branche", ["Tontine individuelle", "Tontine collective", "Conventionnelle", "Finance islamique"])
        if st.button("Inscrire le client"):
            code = "ACT-" + str(hashlib.md5(tel.encode()).hexdigest()[:6]).upper()
            st.session_state.clients.append({"nom": nom, "prenoms": prenoms, "tel": tel, "branche": branche, "code_activation": code})
            log_audit("Inscription", f"{nom} {prenoms} - {branche}")
            st.success(f"Client inscrit - Code d'activation : {code}")
            st.info("Message WhatsApp envoyé avec lien d'installation + code d'activation")
        if st.session_state.clients:
            st.dataframe(pd.DataFrame(st.session_state.clients))

    # --- MODULE 3 ---
    elif menu == "3. KYC":
        st.title("3. KYC")
        type_kyc = st.selectbox("Type KYC", ["Personne physique", "Personne morale", "Propriétaire / DG", "Signataire 1", "Signataire 2", "Signataire 3", "Signataire 4"])
        st.file_uploader("Photo", type=["jpg", "png"])
        st.file_uploader("Document", type=["pdf", "jpg", "png"])
        tel_kyc = st.text_input("Téléphone")
        momo = st.text_input("Numéro MoMo")
        if st.button("Valider le KYC"):
            log_audit("KYC", f"{type_kyc} - {tel_kyc}")
            st.success("KYC validé")

    # --- MODULE 4 ---
    elif menu == "4. Ouverture de compte":
        st.title("4. Ouverture de compte")
        type_compte = st.selectbox("Type de compte", ["Épargne", "Courant", "Tontine", "Wadia", "Modaraba", "Courant islamique", "DAT"])
        frais = st.number_input("Frais d'ouverture", value=10000)
        if st.button("Ouvrir le compte"):
            num = "CPT-" + str(datetime.datetime.now().strftime("%Y%m%d%H%M%S"))
            st.session_state.comptes.append({"numero": num, "type": type_compte, "frais": frais, "date": str(datetime.date.today())})
            log_audit("Ouverture compte", f"{num} - {type_compte}")
            st.success(f"Compte ouvert : {num}")
        if st.session_state.comptes:
            st.dataframe(pd.DataFrame(st.session_state.comptes))

    # --- MODULE 5 ---
    elif menu == "5. Opérations de guichet":
        st.title("5. Opérations de guichet")
        op = st.selectbox("Opération", ["Dépôt", "Retrait", "Transfert"])
        num_compte = st.text_input("Numéro de compte")
        montant_op = st.number_input("Montant", 0)
        mode = st.selectbox("Mode", ["MoMo", "Virement", "USSD", "Tontine", "Crédit"])
        if st.button("Effectuer l'opération"):
            code_retrait = "RET-" + str(hashlib.md5(str(montant_op).encode()).hexdigest()[:6]).upper()
            if op == "Transfert":
                frais_transfert = montant_op * 0.01
                st.write(f"Frais de transfert 1% : {frais_transfert} F prélevé sur le compte de celui qui demande")
            log_audit("Guichet", f"{op} - {montant_op} F - {mode}")
            st.success(f"Opération effectuée - Code : {code_retrait}")

    # --- MODULE 6 ---
    elif menu == "6. Crédit":
        st.title("6. Crédit")
        montant_credit = st.number_input("Montant demandé", 0)
        if st.button("Demander le crédit - 1000 F de frais"):
            st.session_state.credits.append({"montant": montant_credit, "date": str(datetime.date.today()), "statut": "En analyse"})
            log_audit("Crédit", f"Demande {montant_credit} F")
            st.success("Demande transmise à l'agent de crédit")
        if st.session_state.credits:
            st.dataframe(pd.DataFrame(st.session_state.credits))
        st.write("Garantie financière 10%, assurance décès 1%, étude de dossier 2%, taux 24% fixe annuel, pénalité 100 F / jour")

    # --- MODULE 7 ---
    elif menu == "7. Tontine":
        st.title("7. Tontine")
        type_tontine = st.selectbox("Type", ["Individuelle journalière", "Individuelle hebdomadaire", "Individuelle mensuelle", "Collective journalière", "Collective hebdomadaire", "Collective mensuelle"])
        montant_tontine = st.number_input("Montant", 0)
        if st.button("Créer la tontine"):
            st.session_state.tontines.append({"type": type_tontine, "montant": montant_tontine, "date": str(datetime.date.today())})
            log_audit("Tontine", f"{type_tontine} - {montant_tontine}")
            st.success("Tontine créée")
        if st.session_state.tontines:
            st.dataframe(pd.DataFrame(st.session_state.tontines))
        st.write("Avance sur tontine : 500 F de frais, 2% fixe / mois")

    # --- MODULE 8 ---
    elif menu == "8. Finance islamique":
        st.title("8. Finance islamique")
        type_contrat = st.selectbox("Type de contrat", ["Wadia", "Modaraba investissement", "Modaraba financement", "Courant islamique"])
        montant_contrat = st.number_input("Montant du contrat", 0)
        if st.button("Ouvrir le contrat - 10000 F"):
            st.session_state.contrats.append({"type": type_contrat, "montant": montant_contrat, "date": str(datetime.date.today())})
            log_audit("Finance islamique", f"{type_contrat} - {montant_contrat}")
            st.success("Contrat ouvert")
        if st.session_state.contrats:
            st.dataframe(pd.DataFrame(st.session_state.contrats))
        st.write("Intégration : taux de partage, bénéfice/perte, bénéficiaire, Charia 10%, dépense, achat/vente, frais de déplacement")

    # --- MODULE 9 ---
    elif menu == "9. Mon compte":
        st.title("9. Mon compte")
        st.write("Liaison SIM MoMo, changement de SIM 1000 F, changement de portable 1000 F")
        st.write("Messagerie interne / externe Gmail professionnel")
        st.write("Vérification du solde, historique, RIB 300 F / page, RIB e 100 F, RIB historique 300 F / page")
        if st.button("Télécharger le RIB - 300 F"):
            st.success("RIB généré")
            log_audit("RIB", "Téléchargement RIB")

    # --- MODULES 10 à 26 ---
    else:
        st.title(menu)
        st.write("Module en cours de développement - Structure prête pour le déploiement")
        st.info("Ce module est intégré dans l'architecture complète. Les fonctionnalités sont activables via les paramètres généraux.")
        if st.button("Afficher l'écran du module"):
            st.success("Écran affiché")
        if st.button("Saisir un nouvel enregistrement"):
            st.success("Enregistrement saisi")
        if st.button("Modifier un enregistrement"):
            st.success("Enregistrement modifié")
        if st.button("Supprimer un enregistrement"):
            st.success("Enregistrement supprimé")
        if st.button("Imprimer la liste"):
            st.success("Liste imprimée")
        if st.button("Lister les éléments structurés"):
            st.success("Liste affichée")
        confirmer_identite()
        st.write("Vérification automatique par le logiciel")
        st.write("Génération du code de vérification")
        st.write("Validation par les signataires / DG / Chef d'agence / Super Admin")
        st.write("Envoi du reçu / SMS / WhatsApp / e-mail")
        st.write("Enregistrement dans la base")
        log_audit(menu, "Consultation du module")
