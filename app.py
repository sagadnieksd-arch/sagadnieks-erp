import streamlit as st
import pandas as pd

# Konfigurācija
st.set_page_config(page_title="NPS Sagadnieks", layout="wide")

# Inicializējam datubāzi (sesijas atmiņā, vēlāk pieslēgsim failu)
if 'db' not in st.session_state:
    st.session_state.db = pd.DataFrame(columns=[
        "Artikuls", "Nosaukums", "Atlikums", "Iepirkums_ar_PVN", "Iepirkums_bez_PVN", "Pardosana_ar_PVN", "Pardosana_bez_PVN"
    ])

# Sānu izvēlne
st.sidebar.title("NPS Sagadnieks")
page = st.sidebar.radio("Izvēlne", ["Noliktava", "Ienākošās pavadzīmes", "Izejošās pavadzīmes", "KLIENTU SKATS"])

# --- 1. IENĀKOŠĀS PAVADZĪMES ---
if page == "Ienākošās pavadzīmes":
    st.header("📥 Jauna ienākošā pavadzīme")
    with st.form("input_form"):
        col1, col2 = st.columns(2)
        with col1:
            art = st.text_input("Artikuls")
            nos = st.text_input("Preces nosaukums")
            daudz = st.number_input("Daudzums", min_value=1, step=1)
        with col2:
            i_pvn = st.number_input("Iepirkuma cena (ar PVN 21%)", format="%.2f")
            p_pvn = st.number_input("Pārdošanas cena (ar PVN 21%)", format="%.2f")
        
        if st.form_submit_button("Grāmatot noliktavā"):
            # Aprēķini
            i_bez = i_pvn / 1.21
            p_bez = p_pvn / 1.21
            pelna = p_bez - i_bez
            
            new_data = {
                "Artikuls": art, "Nosaukums": nos, "Atlikums": daudz, 
                "Iepirkums_ar_PVN": i_pvn, "Iepirkums_bez_PVN": round(i_bez, 4),
                "Pardosana_ar_PVN": p_pvn, "Pardosana_bez_PVN": round(p_bez, 4)
            }
            st.session_state.db = pd.concat([st.session_state.db, pd.DataFrame([new_data])], ignore_index=True)
            st.success(f"Iegrāmatots! Peļņa bez PVN: {pelna:.2f} €/gab")

# --- 2. NOLIKTAVA ---
elif page == "Noliktava":
    st.header("📦 Noliktavas atlikumi un peļņa")
    if not st.session_state.db.empty:
        # Pievienojam aprēķināto peļņu skatam
        df = st.session_state.db.copy()
        df['Peļņa uz gab (bez PVN)'] = df['Pardosana_bez_PVN'] - df['Iepirkums_bez_PVN']
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Noliktava ir tukša.")

# --- 3. IZEJOŠĀS ---
elif page == "Izejošās pavadzīmes":
    st.header("📤 Izrakstīt pavadzīmi")
    st.warning("Šī funkcija vēl tiek izstrādāta - šeit varēs izvēlēties preces un mazināt atlikumu.")

# --- 4. KLIENTU SKATS ---
elif page == "KLIENTU SKATS":
    st.header("🚜 Pieejamais klāsts")
    st.subheader("Informācija klientiem")
    if not st.session_state.db.empty:
        # Klients redz tikai to, ko drīkst
        klientam = st.session_state.db[["Artikuls", "Nosaukums", "Atlikums", "Pardosana_ar_PVN"]]
        klientam.columns = ["Kods", "Prece", "Pieejams", "Cena ar PVN (EUR)"]
        st.table(klientam)
    else:
        st.write("Nav pieejamu preču.")
