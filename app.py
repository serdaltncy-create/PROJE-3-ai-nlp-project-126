import json

import pandas as pd
import streamlit as st

from nlp_core import analyze_batch, analyze_text


st.set_page_config(
    page_title="NLP Studio",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background: #fffbeb; }
    [data-testid="stSidebar"] { background: #4a3909; }
    [data-testid="stSidebar"] * { color: #fff8e1; }
    .hero {
        padding: 1.2rem 1.4rem;
        border-radius: 16px;
        background: linear-gradient(135deg, #6d4c00 0%, #c18a00 100%);
        color: white;
        margin-bottom: 1rem;
    }
    .hero h1 { margin: 0; color: white; font-size: 2rem; }
    .hero p { margin: 0.35rem 0 0; color: #fff1c2; }
    [data-testid="stMetric"] {
        background: #fffdf5;
        border: 1px solid #ead9a4;
        border-radius: 12px;
        padding: 0.75rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "history" not in st.session_state:
    st.session_state.history = []


def result_to_rows(results):
    rows = []
    for item in results:
        rows.append({
            "Metin": item["text"],
            "Dil": item["language"],
            "Duygu": item["sentiment"]["label"],
            "Duygu Skoru": item["sentiment"]["score"],
            "Güven": item["sentiment"]["confidence"],
            "Kelime": item["statistics"]["Kelime"],
        })
    return rows


with st.sidebar:
    st.markdown("## ✦ NLP Studio")
    st.caption("Metin analizi çalışma alanı")
    page = st.radio(
        "Bölüm",
        ["Tekli analiz", "Toplu analiz", "Geçmiş"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Özellikler**")
    st.markdown("- Duygu analizi\n- Anahtar kelime\n- Varlık algılama\n- Metin istatistikleri")

st.markdown(
    '<div class="hero"><h1>Yapay Zeka ile Metin Analizi</h1>'
    '<p>Metni inceleyin, duygu ve yapısal bilgileri tek ekrandan görün.</p></div>',
    unsafe_allow_html=True,
)

if page == "Tekli analiz":
    sample = st.selectbox(
        "Örnek metin",
        [
            "Örnek seçin",
            "Bu harika bir deneyimdi; hızlı, kaliteli ve tavsiye edilebilir.",
            "The service was terrible and I was deeply disappointed.",
        ],
    )
    default_text = "" if sample == "Örnek seçin" else sample
    text = st.text_area(
        "Analiz edilecek metin",
        value=default_text,
        height=180,
        placeholder="Türkçe veya İngilizce metninizi buraya yazın...",
        max_chars=20000,
    )

    analyze = st.button("Analiz Et", type="primary", use_container_width=True)
    if analyze:
        try:
            result = analyze_text(text)
            st.session_state.history.insert(
                0,
                {"text": text.strip(), "language": result["language"], "sentiment": result["sentiment"]["label"]},
            )
            st.session_state.history = st.session_state.history[:20]

            sentiment = result["sentiment"]
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Dil", result["language"])
            m2.metric("Duygu", sentiment["label"])
            m3.metric("Güven", f"{sentiment['confidence']:.1%}")
            m4.metric("Kelime", result["statistics"]["Kelime"])

            left, right = st.columns([1.25, 1])
            with left:
                st.subheader("Anahtar Kelimeler")
                keywords = result["keywords"]
                if keywords:
                    keyword_df = pd.DataFrame(keywords, columns=["Kelime", "Geçiş"])
                    st.bar_chart(keyword_df.set_index("Kelime"))
                else:
                    st.info("Anahtar kelime bulunamadı.")

                st.subheader("Metin İstatistikleri")
                st.dataframe(
                    pd.DataFrame([result["statistics"]]),
                    hide_index=True,
                    use_container_width=True,
                )
            with right:
                st.subheader("Algılanan Varlıklar")
                entity_rows = [
                    {"Tür": entity_type, "Değer": value}
                    for entity_type, values in result["entities"].items()
                    for value in values
                ]
                if entity_rows:
                    st.dataframe(entity_rows, hide_index=True, use_container_width=True)
                else:
                    st.caption("E-posta, URL veya sayısal ifade bulunamadı.")

            st.download_button(
                "JSON İndir",
                data=json.dumps(result, ensure_ascii=False, indent=2),
                file_name="nlp_analysis.json",
                mime="application/json",
            )
        except ValueError as error:
            st.warning(str(error))

elif page == "Toplu analiz":
    st.subheader("CSV ile Toplu Analiz")
    st.caption("CSV dosyasının içinde metinleri barındıran bir sütun seçin.")
    uploaded = st.file_uploader("CSV yükle", type=["csv"])
    if uploaded:
        try:
            df = pd.read_csv(uploaded)
            text_column = st.selectbox("Metin sütunu", df.columns)
            if st.button("Tüm Satırları Analiz Et", type="primary"):
                results = analyze_batch(df[text_column].fillna(""))
                if results:
                    output = pd.DataFrame(result_to_rows(results))
                    st.success(f"{len(results)} satır analiz edildi.")
                    st.dataframe(output, use_container_width=True, hide_index=True)
                    st.download_button(
                        "CSV İndir",
                        data=output.to_csv(index=False).encode("utf-8-sig"),
                        file_name="toplu_nlp_analiz.csv",
                        mime="text/csv",
                    )
                else:
                    st.warning("Analiz için metin bulunamadı.")
        except Exception as error:
            st.error(f"CSV işlenirken bir hata oluştu: {error}")
    else:
        st.info("Başlamak için bir CSV dosyası yükleyin.")

else:
    st.subheader("Son Analizler")
    if st.session_state.history:
        st.dataframe(
            pd.DataFrame(st.session_state.history),
            hide_index=True,
            use_container_width=True,
        )
        if st.button("Geçmişi Temizle"):
            st.session_state.history = []
            st.rerun()
    else:
        st.info("Henüz analiz geçmişi yok.")
