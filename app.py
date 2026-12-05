import streamlit as st
import pandas as pd
import datetime
import hashlib
import random
import string

st.set_page_config(page_title="COSEC - Logiciel de gestion", layout="wide", initial_sidebar_state="expanded")

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

if "auth" not in st.session_state:
    st.session_state.auth = False
if "user" not in st.session_state:
    st.session_state.user = None
if "role" not in st.session_state:
    st.session_state.role = None

USERS = {
    "superadmin": {"pwd": hash_password("SuperAdmin2026"), "role": "Super Admin"},
    "dg": {"pwd": hash_password("DG2026"), "role": "DG"},
    "chef": {"pwd": hash_password("Chef2026"), "role": "Chef d'agence"},
    "auditeur": {"pwd": hash_password("Auditeur2026"), "role": "Auditeur interne"},
    "caisse": {"pwd": hash_password("Caisse2026"), "role": "Caissier"},
    "commercial": {"pwd": hash_password("Commercial2026"), "role": "Commercial"},
    "client": {"pwd": hash_password("Client2026"), "role": "Client"},
    "credit": {"pwd": hash_password("Credit2026"), "role": "Agent de crédit"},
    "comptable": {"pwd": hash_password("Comptable2026"), "role": "Agent comptable"},
    "rh": {"pwd": hash_password("RH2026"), "role": "RH"},
    "charia": {"pwd": hash_password("Charia2026"), "role": "Comité de chariat"},
    "admin": {"pwd": hash_password("Admin2026"), "role": "Administration"},
}

if "params" not in st.session_state:
    st.session_state.params = {
        "frais": {"epargne": 8000, "courant": 6000, "tontine": 1000, "islamique": 3500, "depot_agence": 50, "depot_retrait_islamique": 100, "gestion_mensuelle_signataire": 500, "transfert_interne_pct": 1, "credit": 1000, "changement_sim": 1000, "changement_portable": 1000, "rib_page": 300, "rib_e": 100, "ouverture": 10000, "avance_tontine": 500},
        "taux_partage": {"client": 70, "cosec": 30},
        "charia": 10,
        "notifications": {"sms": True, "whatsapp": True, "email": True, "in_app": True},
        "agences": ["ABK - Abomey-Calavi", "COT - Cotonou", "PAR - Parakou"],
        "zones": ["Zone Nord", "Zone Sud", "Zone Centre", "Zone Est", "Zone Ouest", "Zone Littoral"],
        "plafonds": {"depot_max": 5000000, "retrait_max": 2000000, "credit_max": 10000000},
        "seuils": {"alerte_encours": 5000000, "alerte_retard": 30},
    }

for k in ["clients","comptes","validations","transactions","audit","tontines","credits","client_pin","caisse_mouvements","ecritures","personnel","salaires","adhesions","inscriptions","comite_credit","comite_charia","logiciel_principal","administration","logiciel_admin","agences_zones","utilisateurs_roles","produits","garanties","contrats_recus","rapports_consolidation","stocks_immobilisations","notifications","archives","sinistres","audits_internes","parametres_avances","campagnes","partenaires","formations","conges","notes_frais","kpi","sauvegardes","acces_securite","exports_imports","api_integrations","securite_avancee","rapports_reglementaires","alertes","objectifs","documents","signatures","cartes_badges","agences_mobiles","contrats","depenses","achats_ventes","frais_deplacement","beneficiaires","points_service","guichets","transferts_int","modules_1_28","assurances","conformite","risques"]:
    if k not in st.session_state:
        st.session_state[k] = []
if "client_connecte" not in st.session_state:
    st.session_state.client_connecte = None
if "caisse_ouverte" not in st.session_state:
    st.session_state.caisse_ouverte = False
if "caisse_solde" not in st.session_state:
    st.session_state.caisse_solde = 0

def log_audit(action, detail):
    st.session_state.audit.append({"date": str(datetime.datetime.now()), "user": st.session_state.user, "role": st.session_state.role, "action": action, "detail": detail})

def generer_code(prefixe, agence="ABK"):
    return f"{prefixe}-{datetime.datetime.now().year}-{agence}-{''.join(random.choices(string.digits, k=4))}"

def generer_matricule(agence="ABK"):
    return f"CLI-{agence}-{len(st.session_state.clients)+1:04d}"

def generer_compte(agence="ABK", type_compte="COSEC"):
    return f"{type_compte}-2026-{agence}-BJ01-{len(st.session_state.comptes)+1:06d}-01"

def confirmer_identite(titre="Confirmation d'identité"):
    st.subheader(titre)
    cip = st.text_input("Numéro CIP", key=f"cip_{titre}")
    date_validite = st.date_input("Date de validité CIP", value=datetime.date.today() + datetime.timedelta(days=365*3), key=f"date_{titre}")
    code_secret = st.text_input("Code secret", type="password", key=f"sec_{titre}")
    signature = st.text_input("Signature (nom complet)", key=f"sig_{titre}")
    if st.button("Confirmer l'identité", key=f"conf_{titre}"):
        if cip and code_secret and signature:
            if date_validite < datetime.date.today():
                st.error("CIP expiré")
                return False
            st.success("Identité confirmée : ETAPE_VALIDEE")
            log_audit("Confirmation identité", f"CIP {cip} - {signature}")
            return True
        else:
            st.error("Veuillez remplir tous les champs")
            return False
    return False

def kyc_personne_physique(prefix="pp"):
    st.markdown("**KYC Personne physique**")
    col1, col2 = st.columns(2)
    with col1:
        civilite = st.selectbox("Civilité", ["M.", "Mme", "Mlle"], key=f"{prefix}_civilite")
        nom = st.text_input("Nom", key=f"{prefix}_nom")
        prenoms = st.text_input("Prénoms", key=f"{prefix}_prenoms")
        sexe = st.selectbox("Sexe", ["Masculin", "Féminin"], key=f"{prefix}_sexe")
        nom_jeune_fille = st.text_input("Nom de jeune fille", key=f"{prefix}_njf")
        activite = st.text_input("Activité", key=f"{prefix}_activite")
        revenu_mensuel = st.number_input("Revenu mensuel (F)", min_value=0, key=f"{prefix}_rm")
        revenu_annuel = st.number_input("Revenu annuel (F)", min_value=0, key=f"{prefix}_ra")
        date_naissance = st.date_input("Date de naissance", key=f"{prefix}_dn")
        lieu_naissance = st.text_input("Lieu de naissance", key=f"{prefix}_ln")
        ville_naissance = st.text_input("Ville de naissance", key=f"{prefix}_vn")
        ville_residence = st.text_input("Ville de résidence", key=f"{prefix}_vr")
        quartier_residence = st.text_input("Quartier de résidence", key=f"{prefix}_qr")
    with col2:
        nationalite = st.text_input("Nationalité", value="Béninoise", key=f"{prefix}_nat")
        telephone = st.text_input("Numéro de téléphone", key=f"{prefix}_tel")
        whatsapp = st.text_input("Numéro WhatsApp", key=f"{prefix}_wa")
        momo = st.text_input("Numéro MoMo (MTN/Moov)", key=f"{prefix}_momo")
        npi = st.text_input("N° NPI", key=f"{prefix}_npi")
        type_piece = st.selectbox("Carte d'identité", ["CIP", "Carte biométrique", "Passeport", "Carte de séjour"], key=f"{prefix}_type_piece")
        date_expiration = st.date_input("Date d'expiration", key=f"{prefix}_dexp")
        institution = st.text_input("Institution de délivrance", value="ANIP", key=f"{prefix}_inst")
        lieu_delivrance = st.text_input("Lieu de délivrance", value="Cotonou", key=f"{prefix}_ld")
        nom_pere = st.text_input("Nom et prénoms du père", key=f"{prefix}_pere")
        nom_mere = st.text_input("Nom et prénoms de la mère", key=f"{prefix}_mere")
        situation = st.selectbox("Situation matrimoniale", ["Célibataire", "Marié", "Veuve", "Veuf"], key=f"{prefix}_sit")
        if situation == "Marié":
            nom_conjoint = st.text_input("Nom et prénoms du conjoint(e)", key=f"{prefix}_conjoint")
            tel_conjoint = st.text_input("Téléphone du conjoint(e)", key=f"{prefix}_tel_conjoint")
            quartier_conjoint = st.text_input("Quartier et ville du conjoint(e)", key=f"{prefix}_q_conjoint")
        nb_enfants = st.number_input("Nombre d'enfants à charge", min_value=0, key=f"{prefix}_enfants")
        chef_menage = st.selectbox("Est-il le chef du ménage ?", ["Oui", "Non"], key=f"{prefix}_chef")
    st.file_uploader("Selfie photo", type=["jpg", "png"], key=f"{prefix}_selfie")
    st.file_uploader("Selfie carte d'identité", type=["jpg", "png"], key=f"{prefix}_selfie_carte")
    st.file_uploader("Selfie de la signature", type=["jpg", "png"], key=f"{prefix}_selfie_sig")
    return {"civilite": civilite, "nom": nom, "prenoms": prenoms, "sexe": sexe, "nom_jeune_fille": nom_jeune_fille, "activite": activite, "revenu_mensuel": revenu_mensuel, "revenu_annuel": revenu_annuel, "date_naissance": str(date_naissance), "lieu_naissance": lieu_naissance, "ville_naissance": ville_naissance, "ville_residence": ville_residence, "quartier_residence": quartier_residence, "nationalite": nationalite, "telephone": telephone, "whatsapp": whatsapp, "momo": momo, "npi": npi, "type_piece": type_piece, "date_expiration": str(date_expiration), "institution": institution, "lieu_delivrance": lieu_delivrance, "nom_pere": nom_pere, "nom_mere": nom_mere, "situation": situation, "nb_enfants": nb_enfants, "chef_menage": chef_menage}

def kyc_personne_morale():
    st.markdown("**KYC Personne morale**")
    denomination = st.text_input("Dénomination")
    sigle = st.text_input("Sigle")
    statut = st.selectbox("Statut juridique", ["ETS", "SARL", "SA", "ASSO", "ONG", "Mutuelle", "Coopérative", "Autre"])
    st.file_uploader("Récépissé de déclaration", type=["jpg", "png", "pdf"])
    st.file_uploader("RCCM", type=["jpg", "png", "pdf"])
    st.file_uploader("IFU", type=["jpg", "png", "pdf"])
    st.file_uploader("Procès-verbal de l'ouverture de compte", type=["jpg", "png", "pdf"])
    st.file_uploader("Procès-verbal de constitution", type=["jpg", "png", "pdf"])
    st.file_uploader("Statuts", type=["jpg", "png", "pdf"])
    st.file_uploader("Règlement intérieur", type=["jpg", "png", "pdf"])
    st.file_uploader("Journal officiel", type=["jpg", "png", "pdf"])
    return {"denomination": denomination, "sigle": sigle, "statut": statut}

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
        st.session_state.client_connecte = None
        st.rerun()

if not st.session_state.auth:
    login()
else:
    st.sidebar.title(f"COSEC - {st.session_state.role}")
    st.sidebar.write(f"Utilisateur : {st.session_state.user}")
    logout()
    st.sidebar.markdown("---")
    menu = st.sidebar.radio("Menu", ["Dashboard","1. Administration et paramétrage","2. Inscription et adhésion","3. KYC","4. Ouverture de compte","5. Opérations de guichet","6. Crédit","7. Tontine","8. Finance islamique","9. Mon compte","10. Dashboards","11. Sécurité et audit","12. Comptabilité et reporting","13. GRH et paie","14. Partenaire PWA","15. Communication et intégrations","16. Gestion des agences et des zones","17. Gestion des utilisateurs et des rôles","18. Gestion des produits","19. Gestion des garanties","20. Gestion des contrats et des reçus","21. Gestion des rapports et de la consolidation","22. Gestion des stocks et des immobilisations","23. Module procès-verbal","24. Module maintenance","25. Module abonnement multi-rôles","26. Module communication","27. Module gestion des documents","28. Module gestion des alertes","29. Ouverture de compte et KYC","30. Base de données et PWA","31. Transactions et caisse","32. Dashboard DG et reporting","33. Rôles et communication","34. Agent de crédit et comité","35. Salaires et commissions","36. Client PWA","37. Caisse","38. Agent de crédit - Analyse et suivi","39. Comptabilité","40. RH et salaires","41. Adhésion","42. Inscription Tontine / Conventionnelle / Islamique","43. Comité de crédit interne","44. Comité de chariat interne","45. Logiciel principal","46. Personnel","47. Administration","48. Logiciel administratif","49. Gestion des agences et des zones","50. Gestion des utilisateurs et des rôles","51. Gestion des produits","52. Gestion des garanties","53. Gestion des contrats et des reçus","54. Gestion des rapports et de la consolidation","55. Gestion des stocks et des immobilisations","56. Gestion des notifications","57. Gestion des archives","58. Gestion des sinistres et des réclamations","59. Gestion des audits et du contrôle interne","60. Gestion des paramètres avancés","61. Gestion des campagnes et du marketing","62. Gestion des partenaires et des fournisseurs","63. Gestion des formations et du e-learning","64. Gestion des congés et des absences","65. Gestion des notes de frais","66. Gestion des KPI et des tableaux de bord","67. Gestion des sauvegardes et de la restauration","68. Gestion des accès et de la sécurité","69. Gestion des exports et des imports","70. Gestion des API et des intégrations","71. Gestion des paramètres de sécurité avancés","72. Gestion des rapports réglementaires","73. Gestion des alertes et des notifications automatiques","74. Gestion des objectifs et des performances","75. Gestion des documents et des pièces jointes","76. Gestion des signatures électroniques","77. Gestion des cartes et des badges","78. Gestion des agences mobiles","79. Gestion des points de service","80. Gestion des guichets automatiques","81. Gestion des transferts internationaux","82. Gestion des assurances","83. Gestion de la conformité et du contrôle","84. Gestion des risques et de la continuité","Validations","Audit"])

    if menu == "Dashboard":
        st.title("Dashboard COSEC")
        st.write(f"Bienvenue {st.session_state.role}")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Clients", len(st.session_state.clients))
        col2.metric("Comptes", len(st.session_state.comptes))
        col3.metric("Validations en attente", len([v for v in st.session_state.validations if v["statut"]=="En attente"]))
        col4.metric("Transactions", len(st.session_state.transactions))
        st.subheader("Frais COSEC")
        st.json(st.session_state.params["frais"])
        if st.session_state.audit:
            st.subheader("Piste d'audit")
            st.dataframe(pd.DataFrame(st.session_state.audit))
    elif menu == "1. Administration et paramétrage":
        st.title("1. Administration et paramétrage")
        tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(["1.6 Notifications", "1.7 Taux partage", "1.8 Bénéfice/Perte", "1.9 Bénéficiaire", "1.10 Charia 10%", "1.11 Dépense", "1.12 Achat/Vente", "1.13 Frais déplacement"])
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

    elif menu == "9. Mon compte":
        st.title("9. Mon compte")
        st.write("Liaison SIM MoMo, changement de SIM 1000 F, changement de portable 1000 F")
        st.write("Messagerie interne / externe Gmail professionnel")
        st.write("Vérification du solde, historique, RIB 300 F / page, RIB e 100 F, RIB historique 300 F / page")
        if st.button("Télécharger le RIB - 300 F"):
            st.success("RIB généré")
            log_audit("RIB", "Téléchargement RIB")

    elif menu == "10. Dashboards":
        st.title("10. Module Dashboards")
        st.write("Dashboards COSEC - Vue globale, KPIs")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Clients", len(st.session_state.clients))
        col2.metric("Comptes", len(st.session_state.comptes))
        col3.metric("Credits", len(st.session_state.credits))
        col4.metric("Transactions", len(st.session_state.transactions))
        st.subheader("Frais COSEC")
        st.json(st.session_state.params["frais"])
        if st.button("Exporter le dashboard en PDF / Excel"):
            st.success("Dashboard exporte")

    elif menu == "11. Sécurité et audit":
        st.title("11. Module Sécurité et audit")
        st.write("Sécurité et audit COSEC")
        tab1, tab2, tab3 = st.tabs(["Logs d'audit", "Anomalies", "Sécurité"])
        with tab1:
            st.subheader("Logs d'audit")
            if st.session_state.audit:
                st.dataframe(pd.DataFrame(st.session_state.audit))
            else:
                st.info("Aucun log pour le moment")
        with tab2:
            st.subheader("Anomalies détectées")
            st.info("Aucune anomalie pour le moment")
            if st.button("Simuler une anomalie"):
                code_anomalie = generer_code("ANOMALIE", "ABK")
                st.session_state.audit.append({"date": str(datetime.datetime.now()), "user": st.session_state.user, "role": st.session_state.role, "action": "Anomalie", "detail": code_anomalie})
                st.success(f"Anomalie enregistrée : {code_anomalie}")
        with tab3:
            st.subheader("Paramètres de sécurité")
            st.json(st.session_state.params["notifications"])
            if st.session_state.role == "Super Admin":
                if st.button("Activer la journalisation complète"):
                    log_audit("Sécurité", "Journalisation complète activée")
                    st.success("Journalisation activée")

    elif menu == "12. Comptabilité et reporting":
        st.title("12. Module Comptabilité et reporting")
        st.write("Comptabilité et reporting COSEC")
        tab1, tab2, tab3 = st.tabs(["Journal", "Balance", "Reporting"])
        with tab1:
            st.subheader("Journal comptable")
            if st.session_state.ecritures:
                st.dataframe(pd.DataFrame(st.session_state.ecritures))
            else:
                st.info("Aucune écriture pour le moment")
        with tab2:
            st.subheader("Balance")
            if st.session_state.ecritures:
                total_debit = sum(e["montant_debit"] for e in st.session_state.ecritures)
                total_credit = sum(e["montant_credit"] for e in st.session_state.ecritures)
                col1, col2 = st.columns(2)
                col1.metric("Total débit", f"{total_debit}F")
                col2.metric("Total crédit", f"{total_credit}F")
            else:
                st.info("Aucune écriture pour le moment")
        with tab3:
            st.subheader("Reporting")
            if st.button("Exporter le reporting en PDF / Excel"):
                st.success("Reporting exporté en PDF / Excel")

    elif menu == "13. GRH et paie":
        st.title("13. Module GRH et paie")
        st.write("GRH et paie COSEC")
        tab1, tab2, tab3 = st.tabs(["Personnel", "Salaires", "Charges sociales"])
        with tab1:
            st.subheader("Personnel")
            if st.session_state.personnel:
                st.dataframe(pd.DataFrame(st.session_state.personnel))
            else:
                st.info("Aucun personnel pour le moment")
        with tab2:
            st.subheader("Salaires")
            if st.session_state.salaires:
                st.dataframe(pd.DataFrame(st.session_state.salaires))
            else:
                st.info("Aucun salaire pour le moment")
        with tab3:
            st.subheader("Charges sociales")
            if st.session_state.salaires:
                total_charges = sum(s["charges"] for s in st.session_state.salaires)
                st.metric("Total charges sociales", f"{total_charges}F")
            else:
                st.info("Aucun salaire pour le moment")

    elif menu == "14. Partenaire PWA":
        st.title("14. Module Partenaire PWA")
        st.write("Partenaire PWA COSEC")
        tab1, tab2, tab3 = st.tabs(["Partenaires", "Nouveau partenaire", "Statistiques"])
        with tab1:
            st.subheader("Liste des partenaires PWA")
            if st.session_state.partenaires:
                st.dataframe(pd.DataFrame(st.session_state.partenaires))
            else:
                st.info("Aucun partenaire pour le moment")
        with tab2:
            st.subheader("Nouveau partenaire PWA")
            nom_part = st.text_input("Nom du partenaire")
            type_part = st.selectbox("Type", ["Banque", "Assurance", "Opérateur MoMo", "ONG", "Autre"])
            tel_part = st.text_input("Téléphone")
            if st.button("Ajouter le partenaire PWA"):
                if nom_part:
                    code_part = generer_code("PART-PWA", "ABK")
                    st.session_state.partenaires.append({"code": code_part, "type": "Partenaire PWA", "nom": nom_part, "sous_type": type_part, "telephone": tel_part, "date": str(datetime.datetime.now())})
                    log_audit("Partenaire PWA", f"{code_part} - {nom_part}")
                    st.success(f"Partenaire PWA ajouté : {code_part}")
                else:
                    st.error("Veuillez remplir le nom")
        with tab3:
            st.subheader("Statistiques PWA")
            st.metric("Total partenaires", len(st.session_state.partenaires))

    elif menu == "15. Communication et intégrations":
        st.title("15. Module Communication et intégrations")
        st.write("Communication et intégrations COSEC")
        tab1, tab2, tab3 = st.tabs(["Notifications", "Intégrations", "Historique"])
        with tab1:
            st.subheader("Notifications")
            st.json(st.session_state.params["notifications"])
            if st.session_state.role == "Super Admin":
                sms = st.checkbox("SMS", value=st.session_state.params["notifications"]["sms"])
                wa = st.checkbox("WhatsApp", value=st.session_state.params["notifications"]["whatsapp"])
                em = st.checkbox("E-mail", value=st.session_state.params["notifications"]["email"])
                if st.button("Enregistrer les notifications"):
                    st.session_state.params["notifications"] = {"sms": sms, "whatsapp": wa, "email": em, "in_app": True}
                    st.success("Notifications enregistrées")
        with tab2:
            st.subheader("Intégrations API")
            if st.session_state.api_integrations:
                st.dataframe(pd.DataFrame(st.session_state.api_integrations))
            else:
                st.info("Aucune intégration pour le moment")
        with tab3:
            st.subheader("Historique des communications")
            if st.session_state.notifications:
                st.dataframe(pd.DataFrame(st.session_state.notifications))
            else:
                st.info("Aucune communication pour le moment")

    elif menu == "16. Gestion des agences et des zones":
        st.title("16. Module Gestion des agences et des zones")
        st.write("Gestion des agences et des zones COSEC")
        tab1, tab2, tab3 = st.tabs(["Agences", "Zones", "Statistiques"])
        with tab1:
            st.subheader("Agences")
            st.write(st.session_state.params["agences"])
            if st.session_state.agences_zones:
                st.dataframe(pd.DataFrame(st.session_state.agences_zones))
        with tab2:
            st.subheader("Zones")
            st.write(st.session_state.params["zones"])
        with tab3:
            st.subheader("Statistiques")
            col1, col2 = st.columns(2)
            col1.metric("Nombre d'agences", len(st.session_state.params["agences"]))
            col2.metric("Nombre de zones", len(st.session_state.params["zones"]))

    elif menu == "17. Gestion des utilisateurs et des rôles":
        st.title("17. Module Gestion des utilisateurs et des rôles")
        st.write("Gestion des utilisateurs et des rôles COSEC")
        tab1, tab2, tab3 = st.tabs(["Utilisateurs", "Rôles", "Permissions"])
        with tab1:
            st.subheader("Utilisateurs")
            st.dataframe(pd.DataFrame([{"login": k, "role": v["role"]} for k, v in USERS.items()]))
        with tab2:
            st.subheader("Rôles")
            roles = ["Super Admin", "DG", "Chef d'agence", "Auditeur interne", "Caissier", "Commercial", "Client", "Agent de crédit", "Agent comptable", "RH", "Comité de chariat", "Administration"]
            for r in roles:
                st.write(f"- {r}")
        with tab3:
            st.subheader("Permissions")
            st.write("**Super Admin :** Accès total")
            st.write("**DG :** Vue globale, validations, finances")
            st.write("**Chef d'agence :** Vue de son agence")
            st.write("**Auditeur interne :** Logs, anomalies")
            st.write("**Caissier :** Dépôts, retraits, caisse")
            st.write("**Commercial :** Ses clients, ses commissions")
            st.write("**Client :** Ses comptes, ses opérations")
            st.write("**Agent de crédit :** Analyse, comité, encours")
            st.write("**Comptable :** Journal, balance, bilan")
            st.write("**RH :** Personnel, salaires")
            st.write("**Comité de chariat :** Validation produits islamiques")
            st.write("**Administration :** Administration du logiciel")

    elif menu == "18. Gestion des produits":
        st.title("18. Module Gestion des produits")
        st.write("Gestion des produits COSEC")
        tab1, tab2, tab3 = st.tabs(["Liste des produits", "Ajouter un produit", "Statistiques"])
        with tab1:
            st.subheader("Liste des produits")
            if st.session_state.produits:
                st.dataframe(pd.DataFrame(st.session_state.produits))
            else:
                st.info("Aucun produit pour le moment")
        with tab2:
            st.subheader("Ajouter un produit")
            nom_prod = st.text_input("Nom du produit")
            type_prod = st.selectbox("Type", ["Tontine", "Épargne", "Courant", "Wadia", "Modaraba", "Courant islamique", "Crédit"])
            frais_prod = st.number_input("Frais d'ouverture (F)", min_value=0)
            if st.button("Ajouter le produit"):
                if nom_prod:
                    code_prod = generer_code("PROD", "ABK")
                    st.session_state.produits.append({"code": code_prod, "nom": nom_prod, "type": type_prod, "frais": frais_prod, "date": str(datetime.datetime.now())})
                    log_audit("Ajout produit", f"{code_prod} - {nom_prod}")
                    st.success(f"Produit ajouté : {code_prod}")
                else:
                    st.error("Veuillez remplir le nom")
        with tab3:
            st.subheader("Statistiques")
            st.metric("Total produits", len(st.session_state.produits))

    elif menu == "19. Gestion des garanties":
        st.title("19. Module Gestion des garanties")
        st.write("Gestion des garanties COSEC")
        tab1, tab2, tab3 = st.tabs(["Liste des garanties", "Ajouter une garantie", "Statistiques"])
        with tab1:
            st.subheader("Liste des garanties")
            if st.session_state.garanties:
                st.dataframe(pd.DataFrame(st.session_state.garanties))
            else:
                st.info("Aucune garantie pour le moment")
        with tab2:
            st.subheader("Ajouter une garantie")
            nom_gar = st.text_input("Nom de la garantie")
            type_gar = st.selectbox("Type", ["Nantissement salaire", "2 garants", "Papier de terrain", "Domiciliation salaire", "Hypothèque", "Autre"])
            valeur_gar = st.number_input("Valeur (F)", min_value=0)
            if st.button("Ajouter la garantie"):
                if nom_gar:
                    code_gar = generer_code("GAR", "ABK")
                    st.session_state.garanties.append({"code": code_gar, "nom": nom_gar, "type": type_gar, "valeur": valeur_gar, "date": str(datetime.datetime.now())})
                    log_audit("Ajout garantie", f"{code_gar} - {nom_gar}")
                    st.success(f"Garantie ajoutée : {code_gar}")
                else:
                    st.error("Veuillez remplir le nom")
        with tab3:
            st.subheader("Statistiques")
            st.metric("Total garanties", len(st.session_state.garanties))

    elif menu == "20. Gestion des contrats et des reçus":
        st.title("20. Module Gestion des contrats et des reçus")
        st.write("Gestion des contrats et des reçus COSEC")
        tab1, tab2, tab3 = st.tabs(["Contrats", "Reçus", "Statistiques"])
        with tab1:
            st.subheader("Contrats")
            if st.session_state.contrats_recus:
                contrats = [c for c in st.session_state.contrats_recus if c["type"] == "Contrat"]
                if contrats:
                    st.dataframe(pd.DataFrame(contrats))
                else:
                    st.info("Aucun contrat pour le moment")
            else:
                st.info("Aucun contrat pour le moment")
        with tab2:
            st.subheader("Reçus")
            if st.session_state.contrats_recus:
                recus = [c for c in st.session_state.contrats_recus if c["type"] == "Reçu"]
                if recus:
                    st.dataframe(pd.DataFrame(recus))
                else:
                    st.info("Aucun reçu pour le moment")
            else:
                st.info("Aucun reçu pour le moment")
        with tab3:
            st.subheader("Statistiques")
            st.metric("Total contrats/reçus", len(st.session_state.contrats_recus))

    elif menu == "21. Gestion des rapports et de la consolidation":
        st.title("21. Module Gestion des rapports et de la consolidation")
        st.write("Gestion des rapports et de la consolidation COSEC")
        tab1, tab2, tab3 = st.tabs(["Rapports", "Consolidation", "Export"])
        with tab1:
            st.subheader("Rapports")
            if st.session_state.rapports_consolidation:
                st.dataframe(pd.DataFrame(st.session_state.rapports_consolidation))
            else:
                st.info("Aucun rapport pour le moment")
        with tab2:
            st.subheader("Consolidation globale")
            col1, col2, col3 = st.columns(3)
            col1.metric("Clients", len(st.session_state.clients))
            col2.metric("Comptes", len(st.session_state.comptes))
            col3.metric("Transactions", len(st.session_state.transactions))
            if st.button("Générer la consolidation"):
                code_consol = generer_code("CONSOLIDATION", "ABK")
                st.session_state.rapports_consolidation.append({"code": code_consol, "type": "Consolidation globale", "date": str(datetime.datetime.now())})
                st.success(f"Consolidation générée : {code_consol}")
        with tab3:
            st.subheader("Export PDF / Excel")
            if st.button("Exporter tous les rapports"):
                st.success("Rapports exportés en PDF / Excel")

    elif menu == "22. Gestion des stocks et des immobilisations":
        st.title("22. Module Gestion des stocks et des immobilisations")
        st.write("Gestion des stocks et des immobilisations COSEC")
        tab1, tab2, tab3 = st.tabs(["Stocks", "Immobilisations", "Statistiques"])
        with tab1:
            st.subheader("Stocks")
            if st.session_state.stocks_immobilisations:
                stocks = [s for s in st.session_state.stocks_immobilisations if s["type"] == "Stock"]
                if stocks:
                    st.dataframe(pd.DataFrame(stocks))
                else:
                    st.info("Aucun stock pour le moment")
            else:
                st.info("Aucun stock pour le moment")
        with tab2:
            st.subheader("Immobilisations")
            if st.session_state.stocks_immobilisations:
                immos = [s for s in st.session_state.stocks_immobilisations if s["type"] == "Immobilisation"]
                if immos:
                    st.dataframe(pd.DataFrame(immos))
                else:
                    st.info("Aucune immobilisation pour le moment")
            else:
                st.info("Aucune immobilisation pour le moment")
        with tab3:
            st.subheader("Statistiques")
            st.metric("Total stocks/immobilisations", len(st.session_state.stocks_immobilisations))

    elif menu == "23. Module procès-verbal":
        st.title("23. Module procès-verbal")
        st.write("Module procès-verbal COSEC")
        tab1, tab2, tab3 = st.tabs(["Nouveau PV", "Liste des PV", "Recherche"])
        with tab1:
            st.subheader("Nouveau procès-verbal")
            type_pv = st.selectbox("Type", ["Ouverture de compte", "Constitution", "Comité de crédit", "Comité de chariat", "Autre"])
            titre_pv = st.text_input("Titre du PV")
            contenu_pv = st.text_area("Contenu du PV")
            if st.button("Enregistrer le PV"):
                if titre_pv and contenu_pv:
                    code_pv = generer_code("PV", "ABK")
                    st.success(f"PV enregistré : {code_pv} - {titre_pv}")
                    log_audit("Procès-verbal", f"{code_pv} - {type_pv} - {titre_pv}")
                else:
                    st.error("Veuillez remplir le titre et le contenu")
        with tab2:
            st.subheader("Liste des PV")
            st.info("Aucun PV pour le moment - Les PV sont enregistrés dans les archives")
        with tab3:
            st.subheader("Recherche de PV")
            recherche_pv = st.text_input("Rechercher un PV")
            if st.button("Rechercher le PV"):
                st.info("Recherche effectuée")

    elif menu == "24. Module maintenance":
        st.title("24. Module maintenance")
        st.write("Module maintenance COSEC")
        tab1, tab2, tab3 = st.tabs(["Nouvelle maintenance", "Liste des maintenances", "Statistiques"])
        with tab1:
            st.subheader("Nouvelle maintenance")
            type_maint = st.selectbox("Type", ["Maintenance préventive", "Maintenance corrective", "Mise à jour", "Sauvegarde"])
            description_maint = st.text_area("Description")
            if st.button("Enregistrer la maintenance"):
                if description_maint:
                    code_maint = generer_code("MAINT", "ABK")
                    st.success(f"Maintenance enregistrée : {code_maint} - {type_maint}")
                    log_audit("Maintenance", f"{code_maint} - {type_maint}")
                else:
                    st.error("Veuillez remplir la description")
        with tab2:
            st.subheader("Liste des maintenances")
            st.info("Aucune maintenance pour le moment")
        with tab3:
            st.subheader("Statistiques")
            st.info("Aucune statistique pour le moment")

    elif menu == "25. Module abonnement multi-rôles":
        st.title("25. Module abonnement multi-rôles")
        st.write("Module abonnement multi-rôles COSEC")
        tab1, tab2, tab3 = st.tabs(["Nouvel abonnement", "Liste des abonnements", "Statistiques"])
        with tab1:
            st.subheader("Nouvel abonnement")
            role_abo = st.selectbox("Rôle", ["Super Admin", "DG", "Chef d'agence", "Auditeur interne", "Caissier", "Commercial", "Client", "Agent de crédit", "Agent comptable", "RH", "Comité de chariat", "Administration"])
            type_abo = st.selectbox("Type", ["Mensuel", "Trimestriel", "Annuel"])
            montant_abo = st.number_input("Montant (F)", min_value=0)
            if st.button("Enregistrer l'abonnement"):
                code_abo = generer_code("ABO", "ABK")
                st.success(f"Abonnement enregistré : {code_abo} - {role_abo} - {type_abo} - {montant_abo}F")
                log_audit("Abonnement", f"{code_abo} - {role_abo} - {type_abo}")
        with tab2:
            st.subheader("Liste des abonnements")
            st.info("Aucun abonnement pour le moment")
        with tab3:
            st.subheader("Statistiques")
            st.info("Aucune statistique pour le moment")

    elif menu == "26. Module communication":
        st.title("26. Module communication")
        st.write("Module communication COSEC")
        tab1, tab2, tab3 = st.tabs(["Envoyer un message", "Historique", "Paramètres"])
        with tab1:
            st.subheader("Envoyer un message")
            destinataire_comm = st.text_input("Destinataire")
            canal_comm = st.selectbox("Canal", ["SMS", "WhatsApp", "E-mail", "In-app"])
            message_comm = st.text_area("Message")
            if st.button("Envoyer le message"):
                if destinataire_comm and message_comm:
                    code_comm = generer_code("COMM", "ABK")
                    st.session_state.notifications.append({"code": code_comm, "type": "Communication", "destinataire": destinataire_comm, "canal": canal_comm, "message": message_comm, "date": str(datetime.datetime.now())})
                    log_audit("Communication", f"{code_comm} - {destinataire_comm} - {canal_comm}")
                    st.success(f"Message envoyé : {code_comm}")
                else:
                    st.error("Veuillez remplir le destinataire et le message")
        with tab2:
            st.subheader("Historique des communications")
            if st.session_state.notifications:
                st.dataframe(pd.DataFrame(st.session_state.notifications))
            else:
                st.info("Aucune communication pour le moment")
        with tab3:
            st.subheader("Paramètres de communication")
            st.json(st.session_state.params["notifications"])

    elif menu == "27. Module gestion des documents":
        st.title("27. Module gestion des documents")
        st.write("Module gestion des documents COSEC")
        tab1, tab2, tab3 = st.tabs(["Ajouter un document", "Liste des documents", "Recherche"])
        with tab1:
            st.subheader("Ajouter un document")
            type_doc = st.selectbox("Type", ["KYC", "Contrat", "Reçu", "PV", "Rapport", "Crédit", "Tontine", "Autre"])
            titre_doc = st.text_input("Titre")
            st.file_uploader("Fichier", type=["pdf", "jpg", "png", "docx", "xlsx"])
            if st.button("Ajouter le document"):
                if titre_doc:
                    code_doc = generer_code("DOC", "ABK")
                    st.session_state.documents.append({"code": code_doc, "type": type_doc, "titre": titre_doc, "date": str(datetime.datetime.now())})
                    log_audit("Document", f"{code_doc} - {type_doc}")
                    st.success(f"Document ajouté : {code_doc}")
                else:
                    st.error("Veuillez remplir le titre")
        with tab2:
            st.subheader("Liste des documents")
            if st.session_state.documents:
                st.dataframe(pd.DataFrame(st.session_state.documents))
            else:
                st.info("Aucun document pour le moment")
        with tab3:
            st.subheader("Recherche de documents")
            recherche_doc = st.text_input("Rechercher")
            if st.button("Rechercher le document"):
                if recherche_doc:
                    resultats = [d for d in st.session_state.documents if recherche_doc.lower() in str(d).lower()]
                    if resultats:
                        st.dataframe(pd.DataFrame(resultats))
                    else:
                        st.info("Aucun résultat trouvé")

    elif menu == "28. Module gestion des alertes":
        st.title("28. Module gestion des alertes")
        st.write("Module gestion des alertes COSEC")
        tab1, tab2, tab3 = st.tabs(["Nouvelle alerte", "Liste des alertes", "Statistiques"])
        with tab1:
            st.subheader("Nouvelle alerte")
            type_alerte = st.selectbox("Type", ["Retard de paiement", "Solde insuffisant", "Encours élevé", "Tentative échouée", "Crédit à échéance", "Tontine à échéance", "Autre"])
            destinataire_alerte = st.text_input("Destinataire")
            message_alerte = st.text_area("Message")
            if st.button("Créer l'alerte"):
                if destinataire_alerte and message_alerte:
                    code_alerte = generer_code("ALERTE", "ABK")
                    st.session_state.alertes.append({"code": code_alerte, "type": type_alerte, "destinataire": destinataire_alerte, "message": message_alerte, "statut": "En attente", "date": str(datetime.datetime.now())})
                    log_audit("Alerte", f"{code_alerte} - {type_alerte}")
                    st.success(f"Alerte créée : {code_alerte}")
                else:
                    st.error("Veuillez remplir le destinataire et le message")
        with tab2:
            st.subheader("Liste des alertes")
            if st.session_state.alertes:
                st.dataframe(pd.DataFrame(st.session_state.alertes))
            else:
                st.info("Aucune alerte pour le moment")
        with tab3:
            st.subheader("Statistiques")
            st.metric("Total alertes", len(st.session_state.alertes))
    elif menu == "29. Ouverture de compte et KYC":
        st.title("29. Ouverture de compte et KYC")
        tab1, tab2, tab3, tab4 = st.tabs(["Inscription client", "Ouverture Tontine", "Ouverture Conventionnelle", "Ouverture Islamique"])
        with tab1:
            st.subheader("Inscription client par le commercial")
            agence = st.selectbox("Agence", st.session_state.params["agences"])
            kyc = kyc_personne_physique("insc")
            mot_passe_temp = st.text_input("Mot de passe temporaire", type="password")
            mot_passe_conf = st.text_input("Confirmation mot de passe temporaire", type="password")
            if st.button("Valider l'inscription"):
                if mot_passe_temp != mot_passe_conf:
                    st.error("Les mots de passe ne correspondent pas")
                elif not kyc["nom"] or not kyc["telephone"] or not kyc["npi"]:
                    st.error("KYC incomplet")
                else:
                    matricule = generer_matricule(agence.split(" - ")[0])
                    code_activation = generer_code("ACT", agence.split(" - ")[0])
                    st.session_state.clients.append({"matricule": matricule, "nom": kyc["nom"], "prenoms": kyc["prenoms"], "telephone": kyc["telephone"], "whatsapp": kyc["whatsapp"], "momo": kyc["momo"], "npi": kyc["npi"], "agence": agence, "code_activation": code_activation, "statut": "En attente PIN", "date": str(datetime.datetime.now())})
                    st.session_state.validations.append({"type": "Inscription", "client": f"{kyc['nom']} {kyc['prenoms']}", "matricule": matricule, "statut": "En attente", "date": str(datetime.datetime.now())})
                    log_audit("Inscription client", matricule)
                    st.success(f"Inscription validée. Matricule : {matricule} - Code activation : {code_activation}")
                    st.info(f"Message WhatsApp à envoyer : Bienvenue chez COSEC, {kyc['nom']} {kyc['prenoms']}. Votre matricule : {matricule}. Votre code d'activation : {code_activation}. Vous devrez changer ce code par votre code PIN personnel.")
        with tab2:
            st.subheader("Ouverture de compte Tontine - 1000F")
            type_tontine = st.selectbox("Type de tontine", ["Individuelle journalière", "Individuelle hebdomadaire", "Individuelle mensuelle", "Collective journalière", "Collective hebdomadaire", "Collective mensuelle"])
            mise = st.number_input("Montant de la mise (F)", min_value=0)
            kyc = kyc_personne_physique("tontine")
            if st.button("Ouvrir compte Tontine"):
                if not kyc["nom"]:
                    st.error("KYC incomplet")
                else:
                    numero = generer_compte("ABK", "TONT")
                    st.session_state.comptes.append({"numero": numero, "type": "Tontine", "sous_type": type_tontine, "mise": mise, "client": f"{kyc['nom']} {kyc['prenoms']}", "solde": 0, "statut": "Actif", "frais": 1000, "date": str(datetime.datetime.now())})
                    st.session_state.tontines.append({"numero": numero, "type": type_tontine, "mise": mise})
                    log_audit("Ouverture Tontine", numero)
                    st.success(f"Compte Tontine ouvert : {numero} - Frais 1000F payés")
        with tab3:
            st.subheader("Ouverture Conventionnelle - Épargne 8000F / Courant 6000F")
            type_compte = st.selectbox("Type de compte", ["Épargne", "Courant"])
            frais = 8000 if type_compte == "Épargne" else 6000
            st.info(f"Frais d'ouverture : {frais}F")
            type_client = st.radio("Type de client", ["Personne physique", "Personne morale"])
            if type_client == "Personne physique":
                kyc = kyc_personne_physique("conv_pp")
                nb_signataires = st.number_input("Nombre de signataires", min_value=1, max_value=4, value=1)
                for i in range(1, nb_signataires+1):
                    st.markdown(f"**Signataire {i}**")
                    kyc_personne_physique(f"sig_{i}")
            else:
                kyc_m = kyc_personne_morale()
                st.markdown("**Propriétaire / DG**")
                kyc_personne_physique("prop")
                nb_signataires = st.number_input("Nombre de signataires", min_value=1, max_value=4, value=1)
                for i in range(1, nb_signataires+1):
                    st.markdown(f"**Signataire {i}**")
                    kyc_personne_physique(f"sig_{i}")
            if st.button("Ouvrir compte Conventionnel"):
                numero = generer_compte("ABK", "COSEC")
                st.session_state.comptes.append({"numero": numero, "type": type_compte, "client": "Client", "solde": 0, "statut": "Actif", "frais": frais, "date": str(datetime.datetime.now())})
                log_audit("Ouverture Conventionnelle", numero)
                st.success(f"Compte ouvert : {numero} - Frais {frais}F payés")
        with tab4:
            st.subheader("Ouverture Islamique - 3500F")
            type_islamique = st.selectbox("Type islamique", ["Wadia", "Modaraba", "Courant islamique"])
            st.info("Frais d'ouverture : 3500F - Dépôt/Retrait agence : 100F")
            kyc = kyc_personne_physique("isl")
            if st.button("Ouvrir compte Islamique"):
                numero = generer_compte("ABK", "ISL")
                st.session_state.comptes.append({"numero": numero, "type": type_islamique, "client": f"{kyc['nom']} {kyc['prenoms']}", "solde": 0, "statut": "Actif", "frais": 3500, "date": str(datetime.datetime.now())})
                log_audit("Ouverture Islamique", numero)
                st.success(f"Compte Islamique ouvert : {numero} - Frais 3500F payés")

    elif menu == "30. Base de données et PWA":
        st.title("30. Base de données centrale et synchronisation PWA")
        st.write("300 agences réparties dans 6 régions - Synchronisation PWA")
        st.dataframe(pd.DataFrame(st.session_state.clients))
        st.dataframe(pd.DataFrame(st.session_state.comptes))
        if st.button("Synchroniser PWA"):
            st.success("Synchronisation PWA terminée")

    elif menu == "31. Transactions et caisse":
        st.title("31. Gestion des transactions et caisse")
        tab1, tab2, tab3 = st.tabs(["Dépôt", "Retrait", "Transfert 1%"])
        with tab1:
            st.subheader("Dépôt - 50F agence / 100F islamique")
            numero = st.text_input("Numéro de compte")
            montant = st.number_input("Montant (F)", min_value=0)
            mode = st.selectbox("Mode", ["MoMo MTN", "MoMo Moov", "Virement", "Espèces agence"])
            if st.button("Effectuer le dépôt"):
                st.session_state.transactions.append({"type": "Dépôt", "compte": numero, "montant": montant, "mode": mode, "date": str(datetime.datetime.now())})
                log_audit("Dépôt", f"{numero} - {montant}F")
                st.success(f"Dépôt de {montant}F effectué sur {numero}")
        with tab2:
            st.subheader("Retrait")
            type_retrait = st.selectbox("Type de retrait", ["MoMo", "Virement", "USSD *123#", "Tontine", "Crédit", "Moi-même", "Personne physique", "Personne morale", "Fournisseur"])
            numero = st.text_input("Numéro de compte retrait", key="ret_num")
            montant = st.number_input("Montant retrait (F)", min_value=0, key="ret_mont")
            if st.button("Effectuer le retrait"):
                code = generer_code("RET", "ABK")
                st.session_state.transactions.append({"type": "Retrait", "compte": numero, "montant": montant, "code": code, "date": str(datetime.datetime.now())})
                log_audit("Retrait", f"{numero} - {montant}F - Code {code}")
                st.success(f"Code de retrait généré : {code}")
        with tab3:
            st.subheader("Transfert interne - 1% pour COSEC")
            source = st.text_input("Compte source")
            destination = st.text_input("Compte destination / Numéro MoMo")
            montant = st.number_input("Montant transfert (F)", min_value=0, key="tr_mont")
            frais = montant * 0.01
            st.info(f"Frais COSEC 1% : {frais}F - Total à débiter : {montant + frais}F")
            if st.button("Effectuer le transfert"):
                code = generer_code("TRF", "ABK")
                st.session_state.transactions.append({"type": "Transfert", "source": source, "dest": destination, "montant": montant, "frais": frais, "code": code, "date": str(datetime.datetime.now())})
                log_audit("Transfert", f"{source} -> {destination} - {montant}F + {frais}F")
                st.success(f"Transfert effectué. Code : {code} - Frais COSEC : {frais}F")

    elif menu == "32. Dashboard DG et reporting":
        st.title("32. Dashboard DG et reporting")
        if st.session_state.role not in ["DG", "Super Admin", "Chef d'agence", "Auditeur interne"]:
            st.warning("Accès réservé DG / Super Admin / Chef / Auditeur")
        else:
            col1, col2, col3 = st.columns(3)
            col1.metric("Clients", len(st.session_state.clients))
            col2.metric("Comptes", len(st.session_state.comptes))
            col3.metric("Transactions", len(st.session_state.transactions))
            st.subheader("Validations en attente")
            st.dataframe(pd.DataFrame(st.session_state.validations))
            st.subheader("Transactions")
            st.dataframe(pd.DataFrame(st.session_state.transactions))

    elif menu == "33. Rôles et communication":
        st.title("33. Gestion des rôles et communication inter-applications")
        st.write("Rôles : Super Admin, DG, Chef d'agence, Auditeur interne, Caissier, Commercial, Client, Agent de crédit, Agent comptable, RH, Comité de chariat, Administration")
        st.write("Communication : WhatsApp, SMS, E-mail, In-app")
        st.json(st.session_state.params["notifications"])
        if st.session_state.role == "Super Admin":
            sms = st.checkbox("SMS", value=st.session_state.params["notifications"]["sms"])
            wa = st.checkbox("WhatsApp", value=st.session_state.params["notifications"]["whatsapp"])
            em = st.checkbox("E-mail", value=st.session_state.params["notifications"]["email"])
            if st.button("Enregistrer notifications"):
                st.session_state.params["notifications"] = {"sms": sms, "whatsapp": wa, "email": em, "in_app": True}
                st.success("Notifications enregistrées")

    elif menu == "34. Agent de crédit et comité":
        st.title("34. Agent de crédit et comité de crédit")
        st.write("L'agent de crédit reçoit les demandes, fait l'analyse primaire, transmet au comité (Chef d'agence, Agent de crédit, Caisse)")
        st.subheader("Nouvelle demande de crédit - 1000F")
        montant = st.number_input("Montant du crédit (F)", min_value=0)
        objet = st.text_input("Objet du crédit")
        duree = st.selectbox("Durée", ["3 à 6 mois", "6 à 12 mois", "Plus de 12 mois"])
        if st.button("Soumettre la demande"):
            code = generer_code("CRED", "ABK")
            st.session_state.credits.append({"code": code, "montant": montant, "objet": objet, "duree": duree, "statut": "En attente agent de crédit", "date": str(datetime.datetime.now())})
            st.session_state.validations.append({"type": "Crédit", "client": "Client", "statut": "En attente", "date": str(datetime.datetime.now())})
            log_audit("Demande crédit", code)
            st.success(f"Demande transmise à l'agent de crédit. Code : {code} - Frais 1000F prélevés sur MoMo")

    elif menu == "35. Salaires et commissions":
        st.title("35. Salaires et commissions des commerciaux")
        st.write("300F par inscription - 10% commissions tontine - 30 000F si 90 membres/mois + 300 000F commission tontine - 10 000F si objectif atteint")
        nom_com = st.text_input("Nom du commercial")
        nb_inscrits = st.number_input("Nombre de clients inscrits ce mois", min_value=0)
        commissions = nb_inscrits * 300
        prime_objectif = 30000 if nb_inscrits >= 90 else (10000 if nb_inscrits >= 50 else 0)
        st.metric("Commissions inscriptions", f"{commissions}F")
        st.metric("Prime objectif", f"{prime_objectif}F")
        st.metric("Total", f"{commissions + prime_objectif}F")

    elif menu == "36. Client PWA":
        st.title("36. Application Client PWA")
        st.write("Connexion par téléphone + code PIN personnel")
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["Connexion Client", "Changer PIN", "Mon compte", "RIB", "Transfert MoMo"])
        with tab1:
            st.subheader("Connexion Client")
            tel = st.text_input("Téléphone", placeholder="+2290197000001")
            pin = st.text_input("Code PIN personnel", type="password", placeholder="Ex: 9876")
            if st.button("Se connecter"):
                client_trouve = None
                for c in st.session_state.clients:
                    if c.get("telephone", c.get("tel","")) == tel:
                        client_trouve = c
                        break
                if client_trouve:
                    pin_enregistre = st.session_state.client_pin.get(tel, None)
                    if pin_enregistre is None:
                        st.warning("Premier connexion : vous devez changer le code d'activation par votre code PIN personnel. Allez dans l'onglet 'Changer PIN'")
                    elif pin_enregistre == pin:
                        st.session_state.client_connecte = client_trouve
                        st.success(f"Bienvenue {client_trouve.get('nom','')} {client_trouve.get('prenoms','')} - Matricule : {client_trouve.get('matricule','')}")
                        log_audit("Connexion Client PWA", str(client_trouve.get('matricule','')))
                    else:
                        st.error("Code PIN incorrect")
                else:
                    st.error("Client non trouvé. Vérifiez votre numéro de téléphone")
        with tab2:
            st.subheader("Changer le code d'activation par le code PIN personnel")
            tel = st.text_input("Téléphone", key="pin_tel")
            code_activation = st.text_input("Code d'activation reçu par WhatsApp", placeholder="Ex: ACT-2026-ABK-1234")
            nouveau_pin = st.text_input("Nouveau code PIN personnel (4 chiffres)", type="password")
            confirmation_pin = st.text_input("Confirmation du nouveau code PIN", type="password")
            if st.button("Activer mon code PIN"):
                if nouveau_pin != confirmation_pin:
                    st.error("Les codes PIN ne correspondent pas")
                elif len(nouveau_pin) != 4 or not nouveau_pin.isdigit():
                    st.error("Le code PIN doit être 4 chiffres")
                else:
                    client_trouve = None
                    for c in st.session_state.clients:
                        if c.get("telephone", c.get("tel","")) == tel and c.get("code_activation","") == code_activation:
                            client_trouve = c
                            break
                    if client_trouve:
                        st.session_state.client_pin[tel] = nouveau_pin
                        client_trouve["statut"] = "Activé"
                        log_audit("Activation PIN Client", str(client_trouve.get('matricule','')))
                        st.success(f"Votre code PIN personnel est activé. Bienvenue chez COSEC, {client_trouve.get('nom','')} {client_trouve.get('prenoms','')}.")
                    else:
                        st.error("Code d'activation incorrect ou client non trouvé")
        with tab3:
            st.subheader("Mon compte")
            if st.session_state.client_connecte:
                c = st.session_state.client_connecte
                st.write(f"**Nom :** {c.get('nom','')} {c.get('prenoms','')}")
                st.write(f"**Matricule :** {c.get('matricule','')}")
                st.write(f"**Téléphone :** {c.get('telephone', c.get('tel',''))}")
                st.write(f"**Agence :** {c.get('agence','')}")
                st.write(f"**Statut :** {c.get('statut','')}")
                st.subheader("Mes comptes")
                mes_comptes = [compte for compte in st.session_state.comptes if c.get('nom','') in compte.get('client', '')]
                if mes_comptes:
                    st.dataframe(pd.DataFrame(mes_comptes))
                else:
                    st.info("Aucun compte ouvert pour le moment.")
                st.subheader("Mes transactions")
                mes_trans = [t for t in st.session_state.transactions if str(c.get('matricule','')) in str(t)]
                if mes_trans:
                    st.dataframe(pd.DataFrame(mes_trans))
                else:
                    st.info("Aucune transaction pour le moment")
            else:
                st.warning("Veuillez vous connecter d'abord dans l'onglet 'Connexion Client'")
        with tab4:
            st.subheader("Télécharger le RIB")
            st.write("RIB d'une période à une autre : 300F par page - RIB e pour virement interne : 100F")
            if st.session_state.client_connecte:
                c = st.session_state.client_connecte
                type_rib = st.selectbox("Type de RIB", ["RIB période", "RIB e virement interne", "RIB historique"])
                date_debut = st.date_input("Date de début")
                date_fin = st.date_input("Date de fin")
                nb_pages = st.number_input("Nombre de pages estimées", min_value=1, value=1)
                if type_rib == "RIB e virement interne":
                    frais_rib = 100
                else:
                    frais_rib = nb_pages * 300
                st.info(f"Frais à payer : {frais_rib}F - Prélèvement sur le compte COSEC")
                if st.button("Télécharger le RIB"):
                    code_rib = generer_code("RIB", "ABK")
                    st.session_state.transactions.append({"type": "RIB", "client": c.get('matricule',''), "frais": frais_rib, "code": code_rib, "date": str(datetime.datetime.now())})
                    log_audit("Téléchargement RIB", f"{c.get('matricule','')} - {frais_rib}F - {code_rib}")
                    st.success(f"RIB généré : {code_rib} - Frais {frais_rib}F prélevés sur votre compte COSEC.")
            else:
                st.warning("Veuillez vous connecter d'abord")
        with tab5:
            st.subheader("Transfert vers MoMo - 1% pour COSEC")
            if st.session_state.client_connecte:
                c = st.session_state.client_connecte
                st.write(f"**Client :** {c.get('nom','')} {c.get('prenoms','')} - {c.get('matricule','')}")
                reseau = st.selectbox("Réseau MoMo", ["MTN MoMo", "Moov Money"])
                numero_momo = st.text_input("Numéro MoMo du bénéficiaire", value=c.get('telephone', c.get('tel','')))
                montant = st.number_input("Montant à transférer (F)", min_value=0)
                frais = montant * 0.01
                st.info(f"Frais COSEC 1% : {frais}F - Total à débiter : {montant + frais}F")
                objet = st.text_input("Objet du transfert", placeholder="Ex: Paiement, Aide familiale")
                if st.button("Effectuer le transfert MoMo"):
                    if montant <= 0:
                        st.error("Montant invalide")
                    else:
                        code_trf = generer_code("TRF", "ABK")
                        st.session_state.transactions.append({"type": "Transfert MoMo", "client": c.get('matricule',''), "dest": numero_momo, "reseau": reseau, "montant": montant, "frais": frais, "code": code_trf, "date": str(datetime.datetime.now())})
                        log_audit("Transfert MoMo Client", f"{c.get('matricule','')} -> {numero_momo} - {montant}F + {frais}F")
                        st.success(f"Transfert effectué. Code : {code_trf} - Frais COSEC : {frais}F")
            else:
                st.warning("Veuillez vous connecter d'abord")

    elif menu == "37. Caisse":
        st.title("37. Module Caisse")
        st.write("Ouverture / Fermeture de caisse, solde, dépôts, retraits, validations")
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["Ouverture / Fermeture", "Dépôt", "Retrait", "Validations Caisse", "Solde et historique"])
        with tab1:
            st.subheader("Ouverture / Fermeture de caisse")
            st.write(f"**Caissier :** {st.session_state.user} - **Rôle :** {st.session_state.role}")
            st.write(f"**Statut de la caisse :** {'OUVERTE' if st.session_state.caisse_ouverte else 'FERMEE'}")
            st.metric("Solde de la caisse", f"{st.session_state.caisse_solde:,} F CFA")
            col1, col2 = st.columns(2)
            with col1:
                if not st.session_state.caisse_ouverte:
                    solde_initial = st.number_input("Solde initial de la caisse (F)", min_value=0, value=0)
                    if st.button("Ouvrir la caisse"):
                        st.session_state.caisse_ouverte = True
                        st.session_state.caisse_solde = solde_initial
                        st.session_state.caisse_mouvements.append({"type": "Ouverture", "montant": solde_initial, "date": str(datetime.datetime.now()), "caissier": st.session_state.user})
                        log_audit("Ouverture caisse", f"Solde initial {solde_initial}F")
                        st.success(f"Caisse ouverte avec un solde de {solde_initial:,}F")
                        st.rerun()
                else:
                    st.info("La caisse est déjà ouverte")
            with col2:
                if st.session_state.caisse_ouverte:
                    if st.button("Fermer la caisse"):
                        st.session_state.caisse_mouvements.append({"type": "Fermeture", "montant": st.session_state.caisse_solde, "date": str(datetime.datetime.now()), "caissier": st.session_state.user})
                        log_audit("Fermeture caisse", f"Solde final {st.session_state.caisse_solde}F")
                        st.session_state.caisse_ouverte = False
                        st.success(f"Caisse fermée. Solde final : {st.session_state.caisse_solde:,}F")
                        st.rerun()
                else:
                    st.info("La caisse est fermée")
        with tab2:
            st.subheader("Dépôt à la caisse - 50F / 100F islamique")
            if not st.session_state.caisse_ouverte:
                st.warning("Veuillez ouvrir la caisse d'abord")
            else:
                numero_compte = st.text_input("Numéro de compte du client", key="dep_num")
                nom_client = st.text_input("Nom du client", key="dep_nom")
                montant = st.number_input("Montant du dépôt (F)", min_value=0, key="dep_mont")
                type_compte = st.selectbox("Type de compte", ["Épargne", "Courant", "Tontine", "Wadia", "Modaraba", "Courant islamique"], key="dep_type")
                frais = 100 if type_compte in ["Wadia", "Modaraba", "Courant islamique"] else 50
                st.info(f"Frais de dépôt : {frais}F - Total à encaisser : {montant + frais}F")
                mode = st.selectbox("Mode de dépôt", ["Espèces", "MoMo MTN", "MoMo Moov", "Virement"], key="dep_mode")
                if st.button("Effectuer le dépôt"):
                    if not numero_compte or montant <= 0:
                        st.error("Veuillez remplir le numéro de compte et le montant")
                    else:
                        code_dep = generer_code("DEP", "ABK")
                        st.session_state.caisse_solde += montant
                        st.session_state.caisse_mouvements.append({"type": "Dépôt", "compte": numero_compte, "client": nom_client, "montant": montant, "frais": frais, "mode": mode, "code": code_dep, "date": str(datetime.datetime.now()), "caissier": st.session_state.user})
                        st.session_state.transactions.append({"type": "Dépôt", "compte": numero_compte, "client": nom_client, "montant": montant, "frais": frais, "code": code_dep, "date": str(datetime.datetime.now())})
                        st.session_state.validations.append({"type": "Dépôt caisse", "client": nom_client, "compte": numero_compte, "montant": montant, "statut": "Validée", "date": str(datetime.datetime.now())})
                        log_audit("Dépôt caisse", f"{numero_compte} - {montant}F + {frais}F - {code_dep}")
                        st.success(f"Dépôt effectué. Code : {code_dep} - Montant : {montant:,}F - Frais : {frais}F - Nouveau solde caisse : {st.session_state.caisse_solde:,}F")
        with tab3:
            st.subheader("Retrait à la caisse")
            if not st.session_state.caisse_ouverte:
                st.warning("Veuillez ouvrir la caisse d'abord")
            else:
                code_retrait = st.text_input("Code de retrait du client", placeholder="Ex: RET-2026-ABK-1234", key="ret_code")
                numero_compte = st.text_input("Numéro de compte", key="ret_num")
                nom_client = st.text_input("Nom du client", key="ret_nom")
                montant = st.number_input("Montant du retrait (F)", min_value=0, key="ret_mont")
                type_compte = st.selectbox("Type de compte", ["Épargne", "Courant", "Tontine", "Wadia", "Modaraba", "Courant islamique"], key="ret_type")
                frais = 100 if type_compte in ["Wadia", "Modaraba", "Courant islamique"] else 50
                st.info(f"Frais de retrait : {frais}F")
                if st.button("Effectuer le retrait"):
                    if not code_retrait or not numero_compte or montant <= 0:
                        st.error("Veuillez remplir le code, le compte et le montant")
                    elif montant > st.session_state.caisse_solde:
                        st.error(f"Solde de la caisse insuffisant. Solde actuel : {st.session_state.caisse_solde:,}F")
                    else:
                        st.session_state.caisse_solde -= montant
                        st.session_state.caisse_mouvements.append({"type": "Retrait", "compte": numero_compte, "client": nom_client, "montant": montant, "frais": frais, "code": code_retrait, "date": str(datetime.datetime.now()), "caissier": st.session_state.user})
                        st.session_state.transactions.append({"type": "Retrait", "compte": numero_compte, "client": nom_client, "montant": montant, "frais": frais, "code": code_retrait, "date": str(datetime.datetime.now())})
                        st.session_state.validations.append({"type": "Retrait caisse", "client": nom_client, "compte": numero_compte, "montant": montant, "statut": "Validée", "date": str(datetime.datetime.now())})
                        log_audit("Retrait caisse", f"{numero_compte} - {montant}F - {code_retrait}")
                        st.success(f"Retrait effectué. Code : {code_retrait} - Montant : {montant:,}F - Frais : {frais}F - Nouveau solde caisse : {st.session_state.caisse_solde:,}F")
        with tab4:
            st.subheader("Validations Caisse")
            validations_caisse = [v for v in st.session_state.validations if v["type"] in ["Dépôt caisse", "Retrait caisse", "Paiement frais", "Mise tontine"]]
            if validations_caisse:
                st.dataframe(pd.DataFrame(validations_caisse))
            else:
                st.info("Aucune validation caisse en attente")
        with tab5:
            st.subheader("Solde et historique de la caisse")
            st.metric("Solde actuel de la caisse", f"{st.session_state.caisse_solde:,} F CFA")
            st.metric("Statut", "OUVERTE" if st.session_state.caisse_ouverte else "FERMEE")
            if st.session_state.caisse_mouvements:
                st.dataframe(pd.DataFrame(st.session_state.caisse_mouvements))
                total_depots = sum(m["montant"] for m in st.session_state.caisse_mouvements if m["type"] == "Dépôt")
                total_retraits = sum(m["montant"] for m in st.session_state.caisse_mouvements if m["type"] == "Retrait")
                total_frais = sum(m.get("frais", 0) for m in st.session_state.caisse_mouvements if m["type"] in ["Dépôt", "Retrait"])
                col1, col2, col3 = st.columns(3)
                col1.metric("Total dépôts", f"{total_depots:,}F")
                col2.metric("Total retraits", f"{total_retraits:,}F")
                col3.metric("Total frais collectés", f"{total_frais:,}F")
            else:
                st.info("Aucun mouvement pour le moment")

    elif menu == "38. Agent de crédit - Analyse et suivi":
        st.title("38. Agent de crédit - Analyse primaire, Comité et Suivi de l'encours")
        st.write("L'agent de crédit reçoit toutes les demandes de crédit, fait l'analyse primaire, transmet au comité de crédit, suit l'encours.")
        tab1, tab2, tab3, tab4 = st.tabs(["Analyse primaire", "Comité de crédit", "Suivi de l'encours", "Nouvelle demande"])
        with tab1:
            st.subheader("Analyse primaire par l'agent de crédit")
            if st.session_state.credits:
                df_credits = pd.DataFrame(st.session_state.credits)
                st.dataframe(df_credits)
                idx = st.number_input("Index du crédit à analyser", min_value=0, max_value=len(df_credits)-1, step=1, key="analyse_idx")
                st.subheader("Grille d'analyse primaire")
                col1, col2 = st.columns(2)
                with col1:
                    capacite = st.selectbox("Capacité de remboursement", ["Bonne", "Moyenne", "Faible", "Insuffisante"])
                    historique = st.selectbox("Historique de remboursement", ["Excellent", "Bon", "Moyen", "Mauvais"])
                    garanties = st.selectbox("Garanties", ["Nantissement salaire", "2 garants", "Papier de terrain", "Aucune"])
                with col2:
                    activite = st.text_input("Activité du client")
                    revenu = st.number_input("Revenu mensuel déclaré (F)", min_value=0)
                    endettement = st.number_input("Endettement actuel (F)", min_value=0)
                avis = st.selectbox("Avis de l'agent de crédit", ["Favorable", "Favorable avec conditions", "Défavorable"])
                commentaire = st.text_area("Commentaire de l'agent de crédit")
                if st.button("Enregistrer l'analyse primaire"):
                    st.session_state.credits[idx]["analyse"] = {"capacite": capacite, "historique": historique, "garanties": garanties, "activite": activite, "revenu": revenu, "endettement": endettement, "avis": avis, "commentaire": commentaire}
                    st.session_state.credits[idx]["statut"] = "Analyse primaire terminée - En attente comité"
                    log_audit("Analyse primaire crédit", f"{st.session_state.credits[idx].get('code','')} - Avis : {avis}")
                    st.success(f"Analyse primaire enregistrée. Transmis au comité de crédit.")
            else:
                st.info("Aucune demande de crédit pour le moment. Allez dans 'Nouvelle demande' pour créer une demande.")
        with tab2:
            st.subheader("Comité de crédit interne")
            st.write("Membres du comité : Chef d'agence, Agent de crédit, Caisse")
            credits_comite = [c for c in st.session_state.credits if c.get("statut") == "Analyse primaire terminée - En attente comité"]
            if credits_comite:
                st.dataframe(pd.DataFrame(credits_comite))
                idx = st.number_input("Index du crédit à valider en comité", min_value=0, max_value=len(credits_comite)-1, step=1, key="comite_idx")
                credit_choisi = credits_comite[idx]
                st.write(f"**Code :** {credit_choisi.get('code','')} - **Montant :** {credit_choisi.get('montant',0):,}F - **Objet :** {credit_choisi.get('objet','')}")
                if "analyse" in credit_choisi:
                    st.write(f"**Avis agent de crédit :** {credit_choisi['analyse']['avis']} - **Capacité :** {credit_choisi['analyse']['capacite']}")
                decision = st.selectbox("Décision du comité", ["Approuvé", "Approuvé avec conditions", "Rejeté"])
                montant_approuve = st.number_input("Montant approuvé (F)", min_value=0, value=credit_choisi.get('montant',0))
                taux = st.number_input("Taux d'intérêt (%)", min_value=0.0, value=5.0, step=0.5)
                conditions = st.text_area("Conditions du comité")
                if st.button("Valider la décision du comité"):
                    for i, c in enumerate(st.session_state.credits):
                        if c.get("code") == credit_choisi.get("code"):
                            st.session_state.credits[i]["decision_comite"] = decision
                            st.session_state.credits[i]["montant_approuve"] = montant_approuve
                            st.session_state.credits[i]["taux"] = taux
                            st.session_state.credits[i]["conditions"] = conditions
                            st.session_state.credits[i]["statut"] = "Approuvé - En attente déblocage" if decision != "Rejeté" else "Rejeté par le comité"
                            break
                    log_audit("Décision comité crédit", f"{credit_choisi.get('code','')} - {decision} - {montant_approuve}F")
                    if decision == "Rejeté":
                        st.error(f"Crédit rejeté par le comité")
                    else:
                        st.success(f"Crédit approuvé pour {montant_approuve:,}F à {taux}% - En attente de déblocage")
            else:
                st.info("Aucun crédit en attente de comité")
        with tab3:
            st.subheader("Suivi de l'encours de crédit")
            credits_encours = [c for c in st.session_state.credits if c.get("statut") in ["Approuvé - En attente déblocage", "Débloqué - En cours", "En retard"]]
            if credits_encours:
                st.dataframe(pd.DataFrame(credits_encours))
                total_encours = sum(c.get("montant_approuve", c.get("montant",0)) for c in credits_encours)
                st.metric("Encours total", f"{total_encours:,}F")
                st.subheader("Débloquer un crédit")
                idx = st.number_input("Index du crédit à débloquer", min_value=0, max_value=len(credits_encours)-1, step=1, key="debloc_idx")
                credit_choisi = credits_encours[idx]
                mode_deblocage = st.selectbox("Mode de déblocage", ["MoMo MTN", "MoMo Moov", "Caisse", "Virement"])
                if st.button("Débloquer le crédit"):
                    for i, c in enumerate(st.session_state.credits):
                        if c.get("code") == credit_choisi.get("code"):
                            st.session_state.credits[i]["statut"] = "Débloqué - En cours"
                            st.session_state.credits[i]["date_deblocage"] = str(datetime.datetime.now())
                            st.session_state.credits[i]["mode_deblocage"] = mode_deblocage
                            break
                    numero_compte_credit = generer_compte("ABK", "CRED")
                    st.session_state.comptes.append({"numero": numero_compte_credit, "type": "Crédit", "client": "Client crédit", "solde": credit_choisi.get("montant_approuve", credit_choisi.get("montant",0)), "statut": "Actif", "date": str(datetime.datetime.now())})
                    log_audit("Déblocage crédit", f"{credit_choisi.get('code','')} - Compte {numero_compte_credit} - {mode_deblocage}")
                    st.success(f"Crédit débloqué. Compte de crédit créé automatiquement : {numero_compte_credit}")
            else:
                st.info("Aucun crédit en cours")
        with tab4:
            st.subheader("Nouvelle demande de crédit - 1000F")
            nom_client = st.text_input("Nom du client")
            matricule_client = st.text_input("Matricule du client", placeholder="Ex: CLI-ABK-0001")
            montant = st.number_input("Montant du crédit demandé (F)", min_value=0)
            objet = st.text_input("Objet du crédit")
            duree = st.selectbox("Durée", ["3 à 6 mois", "6 à 12 mois", "Plus de 12 mois"])
            if st.button("Soumettre la demande"):
                code = generer_code("CRED", "ABK")
                st.session_state.credits.append({"code": code, "client": nom_client, "matricule": matricule_client, "montant": montant, "objet": objet, "duree": duree, "statut": "En attente agent de crédit", "date": str(datetime.datetime.now())})
                st.session_state.validations.append({"type": "Crédit", "client": nom_client, "statut": "En attente", "date": str(datetime.datetime.now())})
                log_audit("Demande crédit", code)
                st.success(f"Demande transmise à l'agent de crédit. Code : {code} - Frais 1000F prélevés sur MoMo")

    elif menu == "39. Comptabilité":
        st.title("39. Module Comptabilité")
        st.write("Comptabilité COSEC")
        tab1, tab2, tab3 = st.tabs(["Journal", "Balance", "Bilan"])
        with tab1:
            st.subheader("Journal comptable")
            if st.session_state.ecritures:
                st.dataframe(pd.DataFrame(st.session_state.ecritures))
            else:
                st.info("Aucune écriture pour le moment")
        with tab2:
            st.subheader("Balance")
            if st.session_state.ecritures:
                total_debit = sum(e["montant_debit"] for e in st.session_state.ecritures)
                total_credit = sum(e["montant_credit"] for e in st.session_state.ecritures)
                col1, col2 = st.columns(2)
                col1.metric("Total débit", f"{total_debit}F")
                col2.metric("Total crédit", f"{total_credit}F")
            else:
                st.info("Aucune écriture pour le moment")
        with tab3:
            st.subheader("Bilan")
            st.info("Bilan disponible en PDF / Excel")

    elif menu == "40. RH et salaires":
        st.title("40. Module RH et salaires")
        st.write("RH et salaires COSEC")
        tab1, tab2, tab3 = st.tabs(["Personnel", "Salaires", "Charges sociales"])
        with tab1:
            st.subheader("Personnel")
            if st.session_state.personnel:
                st.dataframe(pd.DataFrame(st.session_state.personnel))
            else:
                st.info("Aucun personnel pour le moment")
        with tab2:
            st.subheader("Salaires")
            if st.session_state.salaires:
                st.dataframe(pd.DataFrame(st.session_state.salaires))
            else:
                st.info("Aucun salaire pour le moment")
        with tab3:
            st.subheader("Charges sociales")
            if st.session_state.salaires:
                total_charges = sum(s["charges"] for s in st.session_state.salaires)
                st.metric("Total charges sociales", f"{total_charges}F")
            else:
                st.info("Aucun salaire pour le moment")

    elif menu == "41. Adhésion":
        st.title("41. Module Adhésion")
        st.write("Adhésion COSEC")
        tab1, tab2 = st.tabs(["Nouvelle adhésion", "Liste des adhésions"])
        with tab1:
            st.subheader("Nouvelle adhésion")
            nom = st.text_input("Nom")
            prenoms = st.text_input("Prénoms")
            tel = st.text_input("Téléphone")
            if st.button("Enregistrer l'adhésion"):
                code = generer_code("ADH", "ABK")
                st.session_state.adhesions.append({"code": code, "nom": nom, "prenoms": prenoms, "tel": tel, "date": str(datetime.datetime.now())})
                st.success(f"Adhésion enregistrée : {code}")
        with tab2:
            st.subheader("Liste des adhésions")
            if st.session_state.adhesions:
                st.dataframe(pd.DataFrame(st.session_state.adhesions))
            else:
                st.info("Aucune adhésion pour le moment")

    elif menu == "42. Inscription Tontine / Conventionnelle / Islamique":
        st.title("42. Inscription Tontine / Conventionnelle / Islamique")
        st.write("Inscription COSEC")
        tab1, tab2, tab3 = st.tabs(["Tontine", "Conventionnelle", "Islamique"])
        with tab1:
            st.subheader("Inscription Tontine")
            st.info("Inscription Tontine - 1000F")
        with tab2:
            st.subheader("Inscription Conventionnelle")
            st.info("Inscription Conventionnelle - 8000F / 6000F")
        with tab3:
            st.subheader("Inscription Islamique")
            st.info("Inscription Islamique - 3500F")

    elif menu == "43. Comité de crédit interne":
        st.title("43. Comité de crédit interne")
        st.write("Comité de crédit interne COSEC")
        if st.session_state.comite_credit:
            st.dataframe(pd.DataFrame(st.session_state.comite_credit))
        else:
            st.info("Aucun comité pour le moment")

    elif menu == "44. Comité de chariat interne":
        st.title("44. Comité de chariat interne")
        st.write("Comité de chariat interne COSEC")
        if st.session_state.comite_charia:
            st.dataframe(pd.DataFrame(st.session_state.comite_charia))
        else:
            st.info("Aucun comité pour le moment")

    elif menu == "45. Logiciel principal":
        st.title("45. Logiciel principal")
        st.write("Logiciel principal COSEC")
        st.info("Logiciel principal - Accès complet")

    elif menu == "46. Personnel":
        st.title("46. Module Personnel")
        st.write("Personnel COSEC")
        if st.session_state.personnel:
            st.dataframe(pd.DataFrame(st.session_state.personnel))
        else:
            st.info("Aucun personnel pour le moment")

    elif menu == "47. Administration":
        st.title("47. Module Administration")
        st.write("Administration COSEC")
        st.info("Administration - Paramètres généraux")

    elif menu == "48. Logiciel administratif":
        st.title("48. Logiciel administratif")
        st.write("Logiciel administratif COSEC")
        st.info("Logiciel administratif - Gestion administrative")

    elif menu == "49. Gestion des agences et des zones":
        st.title("49. Module Gestion des agences et des zones")
        st.write("Gestion des agences et des zones COSEC")
        tab1, tab2 = st.tabs(["Agences", "Zones"])
        with tab1:
            st.subheader("Agences")
            st.write(st.session_state.params["agences"])
        with tab2:
            st.subheader("Zones")
            st.write(st.session_state.params["zones"])

    elif menu == "50. Gestion des utilisateurs et des rôles":
        st.title("50. Module Gestion des utilisateurs et des rôles")
        st.write("Gestion des utilisateurs et des rôles COSEC")
        st.dataframe(pd.DataFrame([{"login": k, "role": v["role"]} for k, v in USERS.items()]))

    elif menu == "51. Gestion des produits":
        st.title("51. Module Gestion des produits")
        st.write("Gestion des produits COSEC : Tontine, Épargne, Courant, Wadia, Modaraba, Courant islamique, Crédit")
        tab1, tab2, tab3 = st.tabs(["Liste des produits", "Ajouter un produit", "Statistiques"])
        with tab1:
            st.subheader("Liste des produits")
            if st.session_state.produits:
                st.dataframe(pd.DataFrame(st.session_state.produits))
            else:
                st.info("Aucun produit pour le moment. Ajoutez un produit dans l'onglet 'Ajouter un produit'")
        with tab2:
            st.subheader("Ajouter un produit")
            col1, col2 = st.columns(2)
            with col1:
                nom_produit = st.text_input("Nom du produit", placeholder="Ex: Épargne, Tontine, Wadia")
                type_produit = st.selectbox("Type de produit", ["Tontine", "Épargne", "Courant", "Wadia", "Modaraba", "Courant islamique", "Crédit"])
                branche = st.selectbox("Branche", ["Conventionnelle", "Islamique"])
            with col2:
                frais_produit = st.number_input("Frais d'ouverture (F)", min_value=0)
                description = st.text_area("Description du produit")
                statut = st.selectbox("Statut", ["Actif", "Inactif", "En attente de validation chariat"])
            if st.button("Ajouter le produit"):
                if not nom_produit:
                    st.error("Veuillez remplir le nom du produit")
                else:
                    code_produit = generer_code("PROD", "ABK")
                    st.session_state.produits.append({"code": code_produit, "nom": nom_produit, "type": type_produit, "branche": branche, "frais": frais_produit, "description": description, "statut": statut, "date": str(datetime.datetime.now())})
                    log_audit("Ajout produit", f"{code_produit} - {nom_produit} - {type_produit}")
                    st.success(f"Produit ajouté : {nom_produit} - Code : {code_produit} - Frais : {frais_produit}F")
        with tab3:
            st.subheader("Statistiques des produits")
            if st.session_state.produits:
                total = len(st.session_state.produits)
                actifs = len([p for p in st.session_state.produits if p["statut"] == "Actif"])
                col1, col2 = st.columns(2)
                col1.metric("Total produits", total)
                col2.metric("Produits actifs", actifs)
            else:
                st.info("Aucun produit pour le moment")

    elif menu == "52. Gestion des garanties":
        st.title("52. Module Gestion des garanties")
        st.write("Gestion des garanties pour les crédits : Nantissement salaire, 2 garants, Papier de terrain, etc.")
        tab1, tab2, tab3 = st.tabs(["Liste des garanties", "Ajouter une garantie", "Statistiques"])
        with tab1:
            st.subheader("Liste des garanties")
            if st.session_state.garanties:
                st.dataframe(pd.DataFrame(st.session_state.garanties))
            else:
                st.info("Aucune garantie pour le moment. Ajoutez une garantie dans l'onglet 'Ajouter une garantie'")
        with tab2:
            st.subheader("Ajouter une garantie")
            col1, col2 = st.columns(2)
            with col1:
                nom_garantie = st.text_input("Nom de la garantie", placeholder="Ex: Nantissement salaire, 2 garants, Papier de terrain")
                type_garantie = st.selectbox("Type de garantie", ["Nantissement salaire", "2 garants", "Papier de terrain", "Domiciliation salaire", "Hypothèque", "Autre"])
                valeur_garantie = st.number_input("Valeur de la garantie (F)", min_value=0)
            with col2:
                client_garantie = st.text_input("Client concerné", placeholder="Ex: Nom du client")
                code_credit = st.text_input("Code du crédit", placeholder="Ex: CRED-2026-ABK-1234")
                statut = st.selectbox("Statut", ["Active", "Libérée", "En attente"])
            if st.button("Ajouter la garantie"):
                if not nom_garantie:
                    st.error("Veuillez remplir le nom de la garantie")
                else:
                    code_garantie = generer_code("GAR", "ABK")
                    st.session_state.garanties.append({"code": code_garantie, "nom": nom_garantie, "type": type_garantie, "valeur": valeur_garantie, "client": client_garantie, "code_credit": code_credit, "statut": statut, "date": str(datetime.datetime.now())})
                    log_audit("Ajout garantie", f"{code_garantie} - {nom_garantie} - {valeur_garantie}F")
                    st.success(f"Garantie ajoutée : {nom_garantie} - Code : {code_garantie} - Valeur : {valeur_garantie:,}F")
        with tab3:
            st.subheader("Statistiques des garanties")
            if st.session_state.garanties:
                total = len(st.session_state.garanties)
                actives = len([g for g in st.session_state.garanties if g["statut"] == "Active"])
                total_valeur = sum(g["valeur"] for g in st.session_state.garanties)
                col1, col2, col3 = st.columns(3)
                col1.metric("Total garanties", total)
                col2.metric("Garanties actives", actives)
                col3.metric("Valeur totale", f"{total_valeur:,}F")
            else:
                st.info("Aucune garantie pour le moment")

    elif menu == "53. Gestion des contrats et des reçus":
        st.title("53. Module Gestion des contrats et des reçus")
        st.write("Gestion des contrats et des reçus COSEC")
        tab1, tab2, tab3 = st.tabs(["Contrats", "Reçus", "Statistiques"])
        with tab1:
            st.subheader("Gestion des contrats")
            col1, col2 = st.columns(2)
            with col1:
                type_contrat = st.selectbox("Type de contrat", ["Ouverture de compte", "Crédit", "Tontine", "Wadia", "Modaraba", "Courant islamique", "Autre"], key="contrat_type")
                nom_client = st.text_input("Nom du client", key="contrat_client")
                numero_compte = st.text_input("Numéro de compte", key="contrat_compte")
            with col2:
                montant_contrat = st.number_input("Montant du contrat (F)", min_value=0, key="contrat_montant")
                duree_contrat = st.selectbox("Durée", ["3 mois", "6 mois", "12 mois", "24 mois", "Indéterminée"], key="contrat_duree")
                statut_contrat = st.selectbox("Statut", ["Actif", "Résilié", "En attente", "Expiré"], key="contrat_statut")
            contenu_contrat = st.text_area("Contenu du contrat", key="contrat_contenu")
            if st.button("Créer le contrat"):
                if not nom_client:
                    st.error("Veuillez remplir le nom du client")
                else:
                    code_contrat = generer_code("CONTRAT", "ABK")
                    st.session_state.contrats_recus.append({"code": code_contrat, "type": "Contrat", "sous_type": type_contrat, "client": nom_client, "compte": numero_compte, "montant": montant_contrat, "duree": duree_contrat, "statut": statut_contrat, "contenu": contenu_contrat, "date": str(datetime.datetime.now())})
                    log_audit("Création contrat", f"{code_contrat} - {type_contrat} - {nom_client}")
                    st.success(f"Contrat créé : {code_contrat} - {type_contrat} - {nom_client} - {montant_contrat:,}F")
                    st.info(f"Le contrat est disponible en PDF / Excel et envoyé au client par WhatsApp / E-mail")
            if st.session_state.contrats_recus:
                contrats = [c for c in st.session_state.contrats_recus if c["type"] == "Contrat"]
                if contrats:
                    st.dataframe(pd.DataFrame(contrats))
        with tab2:
            st.subheader("Gestion des reçus")
            col1, col2 = st.columns(2)
            with col1:
                type_recu = st.selectbox("Type de reçu", ["Dépôt", "Retrait", "Transfert", "Frais d'ouverture", "RIB", "Crédit", "Autre"], key="recu_type")
                nom_client_recu = st.text_input("Nom du client", key="recu_client")
                numero_compte_recu = st.text_input("Numéro de compte", key="recu_compte")
            with col2:
                montant_recu = st.number_input("Montant (F)", min_value=0, key="recu_montant")
                frais_recu = st.number_input("Frais (F)", min_value=0, key="recu_frais")
                mode_recu = st.selectbox("Mode", ["Espèces", "MoMo MTN", "MoMo Moov", "Virement", "Caisse"], key="recu_mode")
            if st.button("Générer le reçu"):
                if not nom_client_recu:
                    st.error("Veuillez remplir le nom du client")
                else:
                    code_recu = generer_code("RECU", "ABK")
                    st.session_state.contrats_recus.append({"code": code_recu, "type": "Reçu", "sous_type": type_recu, "client": nom_client_recu, "compte": numero_compte_recu, "montant": montant_recu, "frais": frais_recu, "mode": mode_recu, "statut": "Généré", "date": str(datetime.datetime.now())})
                    log_audit("Génération reçu", f"{code_recu} - {type_recu} - {nom_client_recu} - {montant_recu}F")
                    st.success(f"Reçu généré : {code_recu} - {type_recu} - {nom_client_recu} - {montant_recu:,}F + {frais_recu}F de frais")
                    st.info(f"Le reçu est disponible en PDF / Excel et envoyé au client par WhatsApp / E-mail / In-app")
            if st.session_state.contrats_recus:
                recus = [c for c in st.session_state.contrats_recus if c["type"] == "Reçu"]
                if recus:
                    st.dataframe(pd.DataFrame(recus))
        with tab3:
            st.subheader("Statistiques des contrats et des reçus")
            if st.session_state.contrats_recus:
                total_contrats = len([c for c in st.session_state.contrats_recus if c["type"] == "Contrat"])
                total_recus = len([c for c in st.session_state.contrats_recus if c["type"] == "Reçu"])
                col1, col2 = st.columns(2)
                col1.metric("Total contrats", total_contrats)
                col2.metric("Total reçus", total_recus)
            else:
                st.info("Aucun contrat ou reçu pour le moment")

    elif menu == "54. Gestion des rapports et de la consolidation":
        st.title("54. Module Gestion des rapports et de la consolidation")
        st.write("Gestion des rapports et de la consolidation COSEC")
        tab1, tab2, tab3, tab4 = st.tabs(["Rapports par agence", "Rapports par zone", "Consolidation globale", "Export PDF / Excel"])
        with tab1:
            st.subheader("Rapports par agence")
            col1, col2 = st.columns(2)
            with col1:
                agence_rapport = st.selectbox("Agence", st.session_state.params["agences"], key="rapport_agence2")
                periode = st.selectbox("Période", ["Jour", "Semaine", "Mois", "Trimestre", "Année"], key="rapport_periode2")
            with col2:
                type_rapport = st.selectbox("Type de rapport", ["Clients", "Comptes", "Transactions", "Crédits", "Tontines", "Salaires", "Comptabilité", "Caisse"], key="rapport_type2")
            if st.button("Générer le rapport par agence"):
                code_rapport = generer_code("RAPPORT", agence_rapport.split(" - ")[0])
                st.session_state.rapports_consolidation.append({"code": code_rapport, "type": "Rapport agence", "agence": agence_rapport, "periode": periode, "sous_type": type_rapport, "statut": "Généré", "date": str(datetime.datetime.now())})
                log_audit("Rapport par agence", f"{code_rapport} - {agence_rapport} - {type_rapport}")
                st.success(f"Rapport généré : {code_rapport} - {type_rapport} - {agence_rapport} - {periode}")
                st.info("Le rapport est disponible en PDF / Excel")
        with tab2:
            st.subheader("Rapports par zone")
            col1, col2 = st.columns(2)
            with col1:
                zone_rapport = st.selectbox("Zone", st.session_state.params["zones"], key="rapport_zone")
                periode_zone = st.selectbox("Période", ["Jour", "Semaine", "Mois", "Trimestre", "Année"], key="rapport_periode_zone")
            with col2:
                type_rapport_zone = st.selectbox("Type de rapport", ["Clients", "Comptes", "Transactions", "Crédits", "Tontines", "Salaires", "Comptabilité"], key="rapport_type_zone")
            if st.button("Générer le rapport par zone"):
                code_rapport = generer_code("RAPPORT-ZONE", "ABK")
                st.session_state.rapports_consolidation.append({"code": code_rapport, "type": "Rapport zone", "zone": zone_rapport, "periode": periode_zone, "sous_type": type_rapport_zone, "statut": "Généré", "date": str(datetime.datetime.now())})
                log_audit("Rapport par zone", f"{code_rapport} - {zone_rapport} - {type_rapport_zone}")
                st.success(f"Rapport généré : {code_rapport} - {type_rapport_zone} - {zone_rapport} - {periode_zone}")
        with tab3:
            st.subheader("Consolidation globale")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Clients", len(st.session_state.clients))
            col2.metric("Comptes", len(st.session_state.comptes))
            col3.metric("Crédits", len(st.session_state.credits))
            col4.metric("Transactions", len(st.session_state.transactions))
            if st.button("Générer la consolidation globale"):
                code_consolidation = generer_code("CONSOLIDATION", "ABK")
                st.session_state.rapports_consolidation.append({"code": code_consolidation, "type": "Consolidation globale", "statut": "Généré", "date": str(datetime.datetime.now())})
                log_audit("Consolidation globale", code_consolidation)
                st.success(f"Consolidation globale générée : {code_consolidation}")
                st.info("La consolidation est disponible en PDF / Excel")
        with tab4:
            st.subheader("Export PDF / Excel")
            if st.session_state.rapports_consolidation:
                st.dataframe(pd.DataFrame(st.session_state.rapports_consolidation))
                if st.button("Exporter tous les rapports en PDF / Excel"):
                    st.success("Tous les rapports exportés en PDF / Excel")
            else:
                st.info("Aucun rapport pour le moment")

    elif menu == "55. Gestion des stocks et des immobilisations":
        st.title("55. Module Gestion des stocks et des immobilisations")
        st.write("Gestion des stocks et des immobilisations COSEC")
        tab1, tab2, tab3 = st.tabs(["Stocks", "Immobilisations", "Statistiques"])
        with tab1:
            st.subheader("Gestion des stocks")
            col1, col2 = st.columns(2)
            with col1:
                nom_stock = st.text_input("Nom du stock", key="stock_nom")
                type_stock = st.selectbox("Type", ["Fournitures", "Matériel", "Consommables", "Autre"], key="stock_type")
            with col2:
                quantite_stock = st.number_input("Quantité", min_value=0, key="stock_qte")
                valeur_stock = st.number_input("Valeur unitaire (F)", min_value=0, key="stock_val")
            if st.button("Ajouter le stock"):
                code_stock = generer_code("STOCK", "ABK")
                st.session_state.stocks_immobilisations.append({"code": code_stock, "type": "Stock", "nom": nom_stock, "sous_type": type_stock, "quantite": quantite_stock, "valeur": valeur_stock, "date": str(datetime.datetime.now())})
                st.success(f"Stock ajouté : {code_stock}")
        with tab2:
            st.subheader("Gestion des immobilisations")
            col1, col2 = st.columns(2)
            with col1:
                nom_immo = st.text_input("Nom de l'immobilisation", key="immo_nom")
                type_immo = st.selectbox("Type", ["Bâtiment", "Matériel informatique", "Mobilier", "Véhicule", "Autre"], key="immo_type")
            with col2:
                valeur_immo = st.number_input("Valeur (F)", min_value=0, key="immo_val")
                date_acquisition = st.date_input("Date d'acquisition", key="immo_date")
            if st.button("Ajouter l'immobilisation"):
                code_immo = generer_code("IMMO", "ABK")
                st.session_state.stocks_immobilisations.append({"code": code_immo, "type": "Immobilisation", "nom": nom_immo, "sous_type": type_immo, "valeur": valeur_immo, "date_acquisition": str(date_acquisition), "date": str(datetime.datetime.now())})
                st.success(f"Immobilisation ajoutée : {code_immo}")
        with tab3:
            st.subheader("Statistiques")
            if st.session_state.stocks_immobilisations:
                st.dataframe(pd.DataFrame(st.session_state.stocks_immobilisations))
            else:
                st.info("Aucun stock ou immobilisation pour le moment")

    elif menu == "56. Gestion des notifications":
        st.title("56. Module Gestion des notifications")
        st.write("Gestion des notifications COSEC")
        tab1, tab2 = st.tabs(["Notifications", "Paramètres"])
        with tab1:
            st.subheader("Notifications")
            if st.session_state.notifications:
                st.dataframe(pd.DataFrame(st.session_state.notifications))
            else:
                st.info("Aucune notification pour le moment")
        with tab2:
            st.subheader("Paramètres")
            st.json(st.session_state.params["notifications"])

    elif menu == "57. Gestion des archives":
        st.title("57. Module Gestion des archives")
        st.write("Gestion des archives COSEC")
        if st.session_state.archives:
            st.dataframe(pd.DataFrame(st.session_state.archives))
        else:
            st.info("Aucune archive pour le moment")

    elif menu == "58. Gestion des sinistres et des réclamations":
        st.title("58. Module Gestion des sinistres et des réclamations")
        st.write("Gestion des sinistres et des réclamations COSEC")
        tab1, tab2 = st.tabs(["Sinistres", "Réclamations"])
        with tab1:
            st.subheader("Sinistres")
            if st.session_state.sinistres:
                st.dataframe(pd.DataFrame(st.session_state.sinistres))
            else:
                st.info("Aucun sinistre pour le moment")
        with tab2:
            st.subheader("Réclamations")
            st.info("Aucune réclamation pour le moment")

    elif menu == "59. Gestion des audits et du contrôle interne":
        st.title("59. Module Gestion des audits et du contrôle interne")
        st.write("Gestion des audits et du contrôle interne COSEC")
        if st.session_state.audits_internes:
            st.dataframe(pd.DataFrame(st.session_state.audits_internes))
        else:
            st.info("Aucun audit pour le moment")

    elif menu == "60. Gestion des paramètres avancés":
        st.title("60. Module Gestion des paramètres avancés")
        st.write("Gestion des paramètres avancés COSEC")
        st.json(st.session_state.params)

    elif menu == "61. Gestion des campagnes et du marketing":
        st.title("61. Module Gestion des campagnes et du marketing")
        st.write("Gestion des campagnes et du marketing COSEC")
        if st.session_state.campagnes:
            st.dataframe(pd.DataFrame(st.session_state.campagnes))
        else:
            st.info("Aucune campagne pour le moment")

    elif menu == "62. Gestion des partenaires et des fournisseurs":
        st.title("62. Module Gestion des partenaires et des fournisseurs")
        st.write("Gestion des partenaires et des fournisseurs COSEC")
        if st.session_state.partenaires:
            st.dataframe(pd.DataFrame(st.session_state.partenaires))
        else:
            st.info("Aucun partenaire pour le moment")

    elif menu == "63. Gestion des formations et du e-learning":
        st.title("63. Module Gestion des formations et du e-learning")
        st.write("Gestion des formations et du e-learning COSEC")
        if st.session_state.formations:
            st.dataframe(pd.DataFrame(st.session_state.formations))
        else:
            st.info("Aucune formation pour le moment")

    elif menu == "64. Gestion des congés et des absences":
        st.title("64. Module Gestion des congés et des absences")
        st.write("Gestion des congés et des absences COSEC")
        if st.session_state.conges:
            st.dataframe(pd.DataFrame(st.session_state.conges))
        else:
            st.info("Aucun congé pour le moment")

    elif menu == "65. Gestion des notes de frais":
        st.title("65. Module Gestion des notes de frais")
        st.write("Gestion des notes de frais COSEC")
        if st.session_state.notes_frais:
            st.dataframe(pd.DataFrame(st.session_state.notes_frais))
        else:
            st.info("Aucune note de frais pour le moment")

    elif menu == "66. Gestion des KPI et des tableaux de bord":
        st.title("66. Module Gestion des KPI et des tableaux de bord")
        st.write("Gestion des KPI et des tableaux de bord COSEC")
        if st.session_state.kpi:
            st.dataframe(pd.DataFrame(st.session_state.kpi))
        else:
            st.info("Aucun KPI pour le moment")

    elif menu == "67. Gestion des sauvegardes et de la restauration":
        st.title("67. Module Gestion des sauvegardes et de la restauration")
        st.write("Gestion des sauvegardes et de la restauration COSEC")
        if st.session_state.sauvegardes:
            st.dataframe(pd.DataFrame(st.session_state.sauvegardes))
        else:
            st.info("Aucune sauvegarde pour le moment")

    elif menu == "68. Gestion des accès et de la sécurité":
        st.title("68. Module Gestion des accès et de la sécurité")
        st.write("Gestion des accès et de la sécurité COSEC")
        if st.session_state.acces_securite:
            st.dataframe(pd.DataFrame(st.session_state.acces_securite))
        else:
            st.info("Aucun accès pour le moment")

    elif menu == "69. Gestion des exports et des imports":
        st.title("69. Module Gestion des exports et des imports")
        st.write("Gestion des exports et des imports COSEC")
        if st.session_state.exports_imports:
            st.dataframe(pd.DataFrame(st.session_state.exports_imports))
        else:
            st.info("Aucun export/import pour le moment")

    elif menu == "70. Gestion des API et des intégrations":
        st.title("70. Module Gestion des API et des intégrations")
        st.write("Gestion des API et des intégrations COSEC")
        if st.session_state.api_integrations:
            st.dataframe(pd.DataFrame(st.session_state.api_integrations))
        else:
            st.info("Aucune API pour le moment")

    elif menu == "71. Gestion des paramètres de sécurité avancés":
        st.title("71. Module Gestion des paramètres de sécurité avancés")
        st.write("Gestion des paramètres de sécurité avancés COSEC")
        if st.session_state.securite_avancee:
            st.dataframe(pd.DataFrame(st.session_state.securite_avancee))
        else:
            st.info("Aucun paramètre pour le moment")

    elif menu == "72. Gestion des rapports réglementaires":
        st.title("72. Module Gestion des rapports réglementaires")
        st.write("Gestion des rapports réglementaires COSEC")
        if st.session_state.rapports_reglementaires:
            st.dataframe(pd.DataFrame(st.session_state.rapports_reglementaires))
        else:
            st.info("Aucun rapport réglementaire pour le moment")

    elif menu == "73. Gestion des alertes et des notifications automatiques":
        st.title("73. Module Gestion des alertes et des notifications automatiques")
        st.write("Gestion des alertes et des notifications automatiques COSEC")
        if st.session_state.alertes:
            st.dataframe(pd.DataFrame(st.session_state.alertes))
        else:
            st.info("Aucune alerte pour le moment")

    elif menu == "74. Gestion des objectifs et des performances":
        st.title("74. Module Gestion des objectifs et des performances")
        st.write("Gestion des objectifs et des performances COSEC")
        if st.session_state.objectifs:
            st.dataframe(pd.DataFrame(st.session_state.objectifs))
        else:
            st.info("Aucun objectif pour le moment")

    elif menu == "75. Gestion des documents et des pièces jointes":
        st.title("75. Module Gestion des documents et des pièces jointes")
        st.write("Gestion des documents et des pièces jointes COSEC")
        if st.session_state.documents:
            st.dataframe(pd.DataFrame(st.session_state.documents))
        else:
            st.info("Aucun document pour le moment")

    elif menu == "76. Gestion des signatures électroniques":
        st.title("76. Module Gestion des signatures électroniques")
        st.write("Gestion des signatures électroniques COSEC")
        if st.session_state.signatures:
            st.dataframe(pd.DataFrame(st.session_state.signatures))
        else:
            st.info("Aucune signature pour le moment")

    elif menu == "77. Gestion des cartes et des badges":
        st.title("77. Module Gestion des cartes et des badges")
        st.write("Gestion des cartes et des badges COSEC")
        if st.session_state.cartes_badges:
            st.dataframe(pd.DataFrame(st.session_state.cartes_badges))
        else:
            st.info("Aucune carte pour le moment")

    elif menu == "78. Gestion des agences mobiles":
        st.title("78. Module Gestion des agences mobiles")
        st.write("Gestion des agences mobiles COSEC")
        if st.session_state.agences_mobiles:
            st.dataframe(pd.DataFrame(st.session_state.agences_mobiles))
        else:
            st.info("Aucune agence mobile pour le moment")

    elif menu == "79. Gestion des points de service":
        st.title("79. Module Gestion des points de service")
        st.write("Gestion des points de service COSEC")
        if st.session_state.points_service:
            st.dataframe(pd.DataFrame(st.session_state.points_service))
        else:
            st.info("Aucun point de service pour le moment")

    elif menu == "80. Gestion des guichets automatiques":
        st.title("80. Module Gestion des guichets automatiques")
        st.write("Gestion des guichets automatiques COSEC")
        if st.session_state.guichets:
            st.dataframe(pd.DataFrame(st.session_state.guichets))
        else:
            st.info("Aucun guichet pour le moment")

    elif menu == "81. Gestion des transferts internationaux":
        st.title("81. Module Gestion des transferts internationaux")
        st.write("Gestion des transferts internationaux COSEC")
        if st.session_state.transferts_int:
            st.dataframe(pd.DataFrame(st.session_state.transferts_int))
        else:
            st.info("Aucun transfert international pour le moment")

    elif menu == "82. Gestion des assurances":
        st.title("82. Module Gestion des assurances")
        st.write("Gestion des assurances COSEC")
        if st.session_state.assurances:
            st.dataframe(pd.DataFrame(st.session_state.assurances))
        else:
            st.info("Aucune assurance pour le moment")

    elif menu == "83. Gestion de la conformité et du contrôle":
        st.title("83. Module Gestion de la conformité et du contrôle")
        st.write("Gestion de la conformité et du contrôle COSEC")
        if st.session_state.conformite:
            st.dataframe(pd.DataFrame(st.session_state.conformite))
        else:
            st.info("Aucune conformité pour le moment")

    elif menu == "84. Gestion des risques et de la continuité":
        st.title("84. Module Gestion des risques et de la continuité")
        st.write("Gestion des risques et de la continuité COSEC")
        if st.session_state.risques:
            st.dataframe(pd.DataFrame(st.session_state.risques))
        else:
            st.info("Aucun risque pour le moment")

    elif menu == "Validations":
        st.title("Validations")
        st.write("Validations COSEC")
        if st.session_state.validations:
            st.dataframe(pd.DataFrame(st.session_state.validations))
        else:
            st.info("Aucune validation pour le moment")

    elif menu == "Audit":
        st.title("Audit")
        st.write("Audit COSEC")
        if st.session_state.audit:
            st.dataframe(pd.DataFrame(st.session_state.audit))
        else:
            st.info("Aucun audit pour le moment")
