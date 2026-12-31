
import streamlit as st
import pandas as pd
import numpy_financial as npf

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Azap Finance",
    layout="wide"
)

st.title("Azap Finance")
st.subheader("Analyse financière et décisions d'investissement")

st.write("Développée par Otniel Prudent")

# ==========================================
# MENU PRINCIPAL
# ==========================================

menu = st.sidebar.selectbox(
    "Choisir un module",
    [
        "Accueil",
        "Valeur future",
        "Valeur actuelle",
        "VAN et TRI",
        "Prêt hypothécaire"
    ]
)

# ==========================================
# FONCTIONS FINANCIÈRES
# ==========================================

def valeur_future(capital, taux, duree):
    return capital * (1 + taux) ** duree


def valeur_actuelle(capital, taux, duree):
    return capital / (1 + taux) ** duree


# ==========================================
# MODULE 1 : ACCUEIL
# ==========================================

if menu == "Accueil":

    st.header("Bienvenue dans Azap Finance")

    st.write("""
    Cette application permet de réaliser
    différents calculs financiers et
    d'analyser la rentabilité des investissements.
    """)

    st.info("Choisissez un module dans le menu à gauche.")

    st.markdown("""
    ### Fonctionnalités

    - Valeur future d'un capital
    - Valeur actuelle d'un capital
    - Valeur actuelle nette (VAN)
    - Taux de rendement interne (TRI)
    - Simulation hypothécaire
    - Tableau d'amortissement
    - Graphiques financiers
    """)


# ==========================================
# MODULE 2 : VALEUR FUTURE
# ==========================================

elif menu == "Valeur future":

    st.header("Calcul de la valeur future")

    capital = st.number_input(
        "Capital initial ($)",
        min_value=0.0,
        value=10000.0
    )

    taux = st.number_input(
        "Taux annuel (%)",
        min_value=0.0,
        value=5.0
    ) / 100

    duree = st.number_input(
        "Nombre d'années",
        min_value=1,
        max_value=100,
        value=10
    )

    if st.button("Calculer"):

        vf = valeur_future(capital, taux, duree)

        st.metric(
            "Valeur future",
            f"{vf:,.2f} $"
        )

        st.metric(
            "Intérêts accumulés",
            f"{vf - capital:,.2f} $"
        )

        annees = list(range(duree + 1))

        valeurs = [
            valeur_future(capital, taux, i)
            for i in annees
        ]

        tableau = pd.DataFrame({
            "Année": annees,
            "Capital": valeurs
        })

        st.line_chart(
            tableau.set_index("Année")
        )

        st.dataframe(tableau)


# ==========================================
# MODULE 3 : VALEUR ACTUELLE
# ==========================================

elif menu == "Valeur actuelle":

    st.header("Calcul de la valeur actuelle")

    capital = st.number_input(
        "Capital futur ($)",
        min_value=0.0,
        value=20000.0
    )

    taux = st.number_input(
        "Taux d'actualisation (%)",
        min_value=0.0,
        value=5.0
    ) / 100

    duree = st.number_input(
        "Nombre d'années",
        min_value=1,
        value=10
    )

    if st.button("Calculer"):

        va = valeur_actuelle(
            capital,
            taux,
            duree
        )

        st.metric(
            "Valeur actuelle",
            f"{va:,.2f} $"
        )


# ==========================================
# MODULE 4 : VAN ET TRI
# ==========================================

elif menu == "VAN et TRI":

    st.header("Analyse de rentabilité")

    investissement = st.number_input(
        "Investissement initial ($)",
        min_value=0.0,
        value=100000.0
    )

    taux = st.number_input(
        "Taux de rendement exigé (%)",
        min_value=0.0,
        value=10.0
    ) / 100

    duree = st.number_input(
        "Durée du projet",
        min_value=1,
        max_value=30,
        value=5
    )

    flux = [-investissement]

    for i in range(1, duree + 1):

        montant = st.number_input(
            f"Flux monétaire - Année {i} ($)",
            value=30000.0
        )

        flux.append(montant)

    if st.button("Analyser le projet"):

        van = npf.npv(taux, flux)
        tri = npf.irr(flux)

        col1, col2 = st.columns(2)

        col1.metric(
            "VAN",
            f"{van:,.2f} $"
        )

        if pd.isna(tri):
            col2.metric("TRI", "Indéterminé")
        else:
            col2.metric(
                "TRI",
                f"{tri * 100:.2f} %"
            )

        if van > 0:

            st.success(
                "Projet rentable au taux exigé."
            )

        elif van < 0:

            st.error(
                "Projet non rentable au taux exigé."
            )

        else:

            st.warning(
                "Projet au seuil de rentabilité."
            )

        tableau = pd.DataFrame({
            "Année": range(len(flux)),
            "Flux monétaires": flux
        })

        st.bar_chart(
            tableau.set_index("Année")
        )

        st.dataframe(tableau)


# ==========================================
# MODULE 5 : PRÊT HYPOTHÉCAIRE
# ==========================================

elif menu == "Prêt hypothécaire":

    st.header("Simulation hypothécaire")

    prix = st.number_input(
        "Prix de la propriété ($)",
        min_value=1.0,
        value=500000.0
    )

    mise = st.number_input(
        "Mise de fonds ($)",
        min_value=0.0,
        max_value=prix,
        value=min(50000.0, prix)
    )

    taux = st.number_input(
        "Taux nominal annuel (%)",
        min_value=0.0,
        value=5.0
    ) / 100

    duree = st.number_input(
        "Amortissement en années",
        min_value=1,
        max_value=40,
        value=25
    )

    if st.button("Calculer le prêt"):

        emprunt = prix - mise

        # Capitalisation semestrielle canadienne
        taux_mensuel = (
            (1 + taux / 2) ** (2 / 12) - 1
        )

        n = duree * 12

        if emprunt == 0:

            mensualite = 0.0
            interets = 0.0

        else:

            mensualite = -npf.pmt(
                taux_mensuel,
                n,
                emprunt
            )

            total = mensualite * n
            interets = total - emprunt

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Montant emprunté",
            f"{emprunt:,.2f} $"
        )

        col2.metric(
            "Mensualité",
            f"{mensualite:,.2f} $"
        )

        col3.metric(
            "Intérêts totaux",
            f"{interets:,.2f} $"
        )

        st.subheader("Tableau d'amortissement")

        solde = emprunt
        donnees = []

        for mois in range(1, n + 1):

            interet = solde * taux_mensuel
            principal = mensualite - interet
            solde = max(0, solde - principal)

            donnees.append([
                mois,
                mensualite,
                principal,
                interet,
                solde
            ])

        tableau = pd.DataFrame(
            donnees,
            columns=[
                "Mois",
                "Paiement",
                "Capital remboursé",
                "Intérêts",
                "Solde restant"
            ]
        )

        st.dataframe(tableau.round(2))

        st.line_chart(
            tableau.set_index("Mois")["Solde restant"]
        )

        st.caption(
            "Simulation à taux constant, hors assurance, "
            "taxes et frais hypothécaires."
        )


# ==========================================
# PIED DE PAGE
# ==========================================

st.sidebar.divider()

st.sidebar.write("Auteur : Otniel Prudent")
st.sidebar.write("Administration et finance")
st.sidebar.write("UQAR - 2026")
