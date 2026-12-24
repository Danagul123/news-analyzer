import os
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from google import genai
from google.genai import types


# =========================================================
# НАСТРОЙКИ
# =========================================================

st.set_page_config(
    page_title="Халықаралық жаңалықтарды талдау жүйесі",
    page_icon="🌐",
    layout="wide"
)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

if not API_KEY:
    st.error(
        "GEMINI_API_KEY табылмады. "
        ".env файлын тексеріңіз."
    )
    st.stop()

client = genai.Client(api_key=API_KEY)


# =========================================================
# ДИЗАЙН
# =========================================================

st.markdown("""
<style>

.stApp {
    background-color: #080f1e;
    color: #e5e7eb;
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

p, label, span {
    color: #cbd5e1;
}

.header-box {
    background: linear-gradient(135deg, #111c35, #172b4d);
    padding: 30px;
    border-radius: 16px;
    border: 1px solid #263c60;
    margin-bottom: 25px;
}

.header-title {
    font-size: 30px;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 10px;
}

.header-subtitle {
    font-size: 15px;
    color: #a9bad3;
}

.info-box {
    background-color: #111c35;
    border: 1px solid #263c60;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 25px;
    color: #cbd5e1;
}

.result-box {
    background-color: #111c35;
    border: 1px solid #263c60;
    border-radius: 12px;
    padding: 22px;
    margin-top: 20px;
}

.footer {
    margin-top: 60px;
    padding: 25px;
    text-align: center;
    background-color: #111c35;
    border: 1px solid #263c60;
    border-radius: 12px;
}

.footer-title {
    color: #94a3b8;
    font-size: 12px;
    letter-spacing: 2px;
    margin-bottom: 10px;
}

.footer-names {
    color: #ffffff;
    font-size: 19px;
    font-weight: 600;
    margin-bottom: 8px;
}

.footer-description {
    color: #94a3b8;
    font-size: 13px;
}

.stTextArea textarea {
    background-color: #111c35 !important;
    color: #ffffff !important;
    border: 1px solid #344968 !important;
    border-radius: 10px !important;
}

.stTextInput input {
    background-color: #111c35 !important;
    color: #ffffff !important;
    border: 1px solid #344968 !important;
}

.stSelectbox div[data-baseweb="select"] {
    background-color: #111c35;
}

.stButton button {
    background-color: #2563eb;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 22px;
    font-weight: 600;
}

.stButton button:hover {
    background-color: #1d4ed8;
    color: white;
}

.stTabs [data-baseweb="tab"] {
    color: #cbd5e1;
    font-size: 16px;
}

.stTabs [aria-selected="true"] {
    color: #60a5fa !important;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# ЖОҒАРҒЫ БӨЛІМ
# =========================================================

st.markdown("""
<div class="header-box">
    <div class="header-title">
        🌐 Халықаралық жаңалықтарды талдау жүйесі
    </div>
    <div class="header-subtitle">
        Жаңалықтарды жіктеу, мазмұнын талдау және
        маңызды ақпаратты анықтау платформасы
    </div>
</div>
""", unsafe_allow_html=True)


st.markdown("""
<div class="info-box">
    <b>Жүйе туралы</b><br><br>
    Бұл жүйе халықаралық жаңалықтардың мазмұнын автоматты түрде
    талдауға арналған. Жаңалық мәтінін енгізу арқылы оның
    тақырыптық санатын анықтауға, қысқаша мазмұнын алуға,
    негізгі ұғымдар мен маңызды фактілерді шығаруға болады.
</div>
""", unsafe_allow_html=True)


# =========================================================
# ҚОСЫМША ФУНКЦИЯ
# =========================================================

def generate_answer(prompt, max_tokens=2000):
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2,
            max_output_tokens=max_tokens
        )
    )

    if not response.text:
        return "Жауап алынбады. Қайта көріңіз."

    return response.text


# =========================================================
# ЕКІ НЕГІЗГІ БӨЛІМ
# =========================================================

tab1, tab2, tab3 = st.tabs([
    "📰 Жаңалықтарды жіктеу",
    "💬 Ақпараттық көмекші",
    "📊 Аналитикалық панель"
])


# =========================================================
# 1-БӨЛІМ. ЖАҢАЛЫҚТАРДЫ ЖІКТЕУ
# =========================================================

with tab1:

    st.markdown("## Жаңалықтарды автоматты жіктеу")

    st.write(
        "Төмендегі өріске халықаралық жаңалықтың мәтінін енгізіңіз. "
        "Жүйе оның тақырыптық санатын анықтайды."
    )

    news_text = st.text_area(
        "Жаңалық мәтіні",
        height=220,
        placeholder="Жаңалық мәтінін осында енгізіңіз...",
        key="classification_news"
    )

    if st.button("✦ Жаңалықты жіктеу", key="classify_button"):

        if not news_text.strip():
            st.warning("Алдымен жаңалық мәтінін енгізіңіз.")

        else:

            classification_prompt = f"""
Сен халықаралық жаңалықтарды жіктейтін сарапшы жүйесің.

Берілген жаңалықты төмендегі бес санаттың ТЕК БІРЕУІНЕ жатқыз:

1. саясат
2. экономика
3. экология
4. қауіпсіздік
5. мәдениет

Жіктеу ережелері:
- саясат: мемлекеттер арасындағы саяси қатынастар,
  сайлау, үкімет, дипломатия, заңдар.
- экономика: сауда, қаржы, бизнес, инвестиция,
  өндіріс, жұмыс орындары.
- экология: климат, қоршаған орта, табиғат,
  су ресурстары, жаңартылатын энергия.
- қауіпсіздік: соғыс, әскери әрекеттер, терроризм,
  қылмыс, төтенше жағдайлар.
- мәдениет: өнер, білім, спорт, тарих,
  мәдени мұра, халықаралық мәдени іс-шаралар.

Егер жаңалық бірнеше тақырыпты қамтыса,
оның негізгі мазмұнына назар аудар.

Жауап форматы:

Санат: [бір санат]

Қысқаша мазмұны:
[2-3 сөйлем]

Негіздеме:
[Неліктен осы санат таңдалғанын түсіндір]

Негізгі ұғымдар:
[3-5 негізгі ұғым]

Жаңалық мәтіні:
{news_text}
"""

            with st.spinner("Жаңалық талданып жатыр..."):

                try:
                    answer = generate_answer(
                        classification_prompt,
                        max_tokens=1200
                    )

                    st.markdown(
                        '<div class="result-box">',
                        unsafe_allow_html=True
                    )

                    st.markdown("### Талдау нәтижесі")
                    st.markdown(answer)

                    st.markdown("</div>", unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"Қате пайда болды: {e}")


# =========================================================
# 2-БӨЛІМ. АҚПАРАТТЫҚ КӨМЕКШІ
# =========================================================

with tab2:

    st.markdown("## Ақпараттық көмекші")

    st.write(
        "Жаңалық мәтінін енгізіп, қажетті талдау түрін таңдаңыз. "
        "Жүйе сұранысқа сәйкес ақпаратты ұсынады."
    )

    assistant_news = st.text_area(
        "Талдауға арналған жаңалық мәтіні",
        height=220,
        placeholder="Жаңалық мәтінін осында енгізіңіз...",
        key="assistant_news"
    )

    assistant_action = st.selectbox(
        "Талдау түрін таңдаңыз",
        [
            "Толық ақпараттық талдау",
            "Қысқаша мазмұндау",
            "Негізгі ұғымдарды анықтау",
            "Маңызды фактілерді анықтау"
        ],
        key="assistant_action"
    )

    question = st.text_input(
        "Қосымша сұрақ (міндетті емес)",
        placeholder="Мысалы: Бұл оқиға Қазақстанға қалай әсер етуі мүмкін?",
        key="assistant_question"
    )

    if st.button("✦ Ақпаратты талдау", key="assistant_button"):

        if not assistant_news.strip():
            st.warning("Алдымен жаңалық мәтінін енгізіңіз.")

        else:

            # ӘР РЕЖИМ ҮШІН ЖЕКЕ НҰСҚАУЛЫҚ

            if assistant_action == "Толық ақпараттық талдау":

                instruction = """
Сен халықаралық жаңалықтарды талдайтын сарапшысың.

Берілген жаңалыққа толық ақпараттық талдау жаса.

Жауапты міндетті түрде төмендегі алты бөлімге бөл:

1. ҚЫСҚАША МАЗМҰНЫ
Оқиғаның мәнін 3-4 сөйлеммен түсіндір.

2. НЕГІЗГІ ФАКТІЛЕР
Оқиғаға қатысты маңызды деректерді көрсет.

3. ҚАТЫСУШЫЛАР
Мәтінде аталған мемлекеттерді, тұлғаларды
және ұйымдарды көрсет. Егер аталмаса, ойдан қоспа.

4. НЕГІЗГІ ҰҒЫМДАР
Маңызды терминдерді анықтап, мағынасын түсіндір.

5. ХАЛЫҚАРАЛЫҚ КОНТЕКСТ
Оқиғаның халықаралық қатынастардағы орнын түсіндір.

6. ЫҚТИМАЛ САЛДАРЫ
Оқиғаның ықтимал маңызы мен салдарын талда.
Болжамдарды нақты фактілерден бөлек көрсет.

Әр бөлімді толық әрі түсінікті жаз.
"""

            elif assistant_action == "Қысқаша мазмұндау":

                instruction = """
Сен жаңалықтарды қысқаша мазмұндайтын редакторсың.

МІНДЕТ:
Берілген жаңалықты тек 3-4 сөйлеммен мазмұнда.

Міндетті түрде:
- Не болғанын айт.
- Қай жерде болғанын көрсет, егер мәтінде берілсе.
- Қатысушыларды көрсет, егер мәтінде берілсе.
- Оқиғаның негізгі нәтижесін жаз.

МАҢЫЗДЫ ШЕКТЕУЛЕР:
- Тек 3-4 сөйлем жаз.
- Тақырыпшалар қолданба.
- Ұзақ түсіндірме берме.
- Терминдер тізімін жасама.
- Халықаралық контекст пен болжамдарды қоспа.
- Жаңалықтағы ақпараттан тыс дерек қоспа.

Нәтиже қысқа әрі нақты болуы керек.
"""

            elif assistant_action == "Негізгі ұғымдарды анықтау":

                instruction = """
Сен мәтіндегі негізгі терминдер мен ұғымдарды анықтайтын сарапшысың.

МІНДЕТ:
Жаңалық мәтінінен 5-8 негізгі ұғымды таңда.

Әр ұғымды мына форматта түсіндір:

1. Ұғым атауы — оның мағынасы.
2. Ұғым атауы — оның мағынасы.

ТАЛАПТАР:
- Әр ұғымның мағынасын 1-2 сөйлеммен түсіндір.
- Ұғымдардың жаңалықпен байланысын көрсет.
- Мәтінде жоқ терминдерді ойдан қоспа.
- Жаңалықты қайта мазмұндама.
- Қосымша саяси немесе экономикалық болжам жасама.

Жауаптың негізгі бөлігі тек ұғымдардан тұруы керек.
"""

            elif assistant_action == "Маңызды фактілерді анықтау":

                instruction = """
Сен жаңалық мәтінінен нақты фактілерді бөліп көрсететін сарапшысың.

МІНДЕТ:
Берілген мәтіннен 3-7 маңызды фактіні анықта.

Фактілерді нөмірленген тізім түрінде жаз.

Әр факт:
- Нақты болуы керек.
- Мәтіндегі ақпаратқа сүйенуі керек.
- Қысқа әрі түсінікті жазылуы керек.

МАҢЫЗДЫ ШЕКТЕУЛЕР:
- Болжам жасама.
- Жеке пікір қоспа.
- Мәтінде жоқ ақпаратты ойдан шығарма.
- Жаңалықты толық мазмұндама.
- Терминдерге жеке түсіндірме берме.

Соңында:
«Мәтінде нақты көрсетілмеген ақпарат» деген бөлім қос.
Егер ондай ақпарат болмаса, бұл туралы қысқаша жаз.
"""

            # ҚОСЫМША СҰРАҚТЫ ҚОСУ

            if question.strip():
                question_instruction = f"""
Пайдаланушының қосымша сұрағы:
{question}

Сұраққа жаңалық мәтініне сүйене отырып жауап бер.
Егер жауап мәтінде жоқ болса, ақпараттың мәтінде көрсетілмегенін айт.
"""
            else:
                question_instruction = ""

            prompt = f"""
{instruction}

ЖАҢАЛЫҚ МӘТІНІ:
{assistant_news}

{question_instruction}

Жауапты қазақ тілінде бер.
Таңдалған талдау режимінің талаптарын қатаң сақта.
"""

            with st.spinner("Ақпарат талданып жатыр..."):

                try:
                    answer = generate_answer(
                        prompt,
                        max_tokens=2500
                    )

                    st.markdown(
                        '<div class="result-box">',
                        unsafe_allow_html=True
                    )

                    st.markdown("### Талдау нәтижесі")
                    st.markdown(answer)

                    st.markdown("</div>", unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"Қате пайда болды: {e}")


# =========================================================
# 3-БӨЛІМ. ИНТЕРАКТИВТІ АНАЛИТИКАЛЫҚ ПАНЕЛЬ
# =========================================================

with tab3:
    st.markdown("## Жаңалықтар санаттарының аналитикасы")
    st.caption("Деректер жиынтығындағы жаңалықтардың тақырыптық таралуын зерттеу")

    # Датасетті жүктеу: алдымен жоба бумасындағы белгілі файлдарды іздеу.
    default_file = None
    for candidate in [
        "100_zhanalyq_dataset.xlsx"
    ]:
        if os.path.exists(candidate):
            default_file = candidate
            break

    uploaded_dataset = st.file_uploader(
        "Деректер жиынтығын жүктеу (Excel немесе CSV)",
        type=["xlsx", "xls", "csv"],
        key="dashboard_dataset"
    )

    @st.cache_data(show_spinner=False)
    def read_dashboard_data(file_bytes, file_name):
        import io
        buffer = io.BytesIO(file_bytes)
        if file_name.lower().endswith(".csv"):
            try:
                return pd.read_csv(buffer, encoding="utf-8-sig")
            except UnicodeDecodeError:
                buffer.seek(0)
                return pd.read_csv(buffer, encoding="cp1251")
        return pd.read_excel(buffer)

    dashboard_df = None
    data_label = None

    try:
        if uploaded_dataset is not None:
            dashboard_df = read_dashboard_data(
                uploaded_dataset.getvalue(), uploaded_dataset.name
            )
            data_label = uploaded_dataset.name
        elif default_file:
            with open(default_file, "rb") as f:
                dashboard_df = read_dashboard_data(f.read(), default_file)
            data_label = default_file
    except Exception as e:
        st.error(f"Деректер файлын оқу мүмкін болмады: {e}")

    if dashboard_df is None:
        st.info(
            "Дашбордты пайдалану үшін 100_zhanalyq_dataset.xlsx файлын "
            "осы app.py орналасқан бумаға қойыңыз немесе жоғарыдан жүктеңіз. "
            "Датасетте 5 санат бойынша 100 жаңалық бар."
        )
    else:
        category_col = "Санат" if "Санат" in dashboard_df.columns else None
        if category_col is None:
            st.error("Файлда 'Санат' бағаны табылмады. Датасет құрылымын тексеріңіз.")
        else:
            data = dashboard_df.copy()
            data[category_col] = data[category_col].astype("string").str.strip()
            data = data.dropna(subset=[category_col])
            data = data[data[category_col] != ""]

            category_order = ["саясат", "экономика", "экология", "қауіпсіздік", "мәдениет"]
            category_map = {x.casefold(): x.capitalize() for x in category_order}
            data[category_col] = data[category_col].map(
                lambda x: category_map.get(str(x).casefold(), str(x))
            )

            title_col = "Тақырып" if "Тақырып" in data.columns else None
            text_col = "Жіктеуге арналған мәтін" if "Жіктеуге арналған мәтін" in data.columns else None
            date_col = "Күні" if "Күні" in data.columns else None
            region_col = "Ел/өңір" if "Ел/өңір" in data.columns else None
            source_col = "Дереккөз" if "Дереккөз" in data.columns else None

            categories = sorted(data[category_col].dropna().unique().tolist())
            category_counts = data[category_col].value_counts().reindex(categories, fill_value=0)
            total_news = len(data)
            top_category = category_counts.idxmax() if total_news else "—"
            top_share = (category_counts.max() / total_news * 100) if total_news else 0

            # Фильтрлер
            st.markdown("### Деректерді сүзгілеу")
            f1, f2 = st.columns([1.15, 1.4])
            with f1:
                selected_categories = st.multiselect(
                    "Жаңалық санаттары",
                    options=categories,
                    default=categories,
                    key="dashboard_categories"
                )
            with f2:
                search_query = st.text_input(
                    "Жаңалықты іздеу",
                    placeholder="Тақырып немесе мәтін бойынша іздеу...",
                    key="dashboard_search"
                )

            filtered = data[data[category_col].isin(selected_categories)].copy()
            if search_query.strip():
                searchable_cols = [c for c in [title_col, text_col, region_col, source_col] if c]
                if searchable_cols:
                    mask = pd.Series(False, index=filtered.index)
                    for col in searchable_cols:
                        mask |= filtered[col].astype("string").str.contains(
                            search_query.strip(), case=False, na=False, regex=False
                        )
                    filtered = filtered[mask]

            filtered_counts = filtered[category_col].value_counts().reindex(
                [c for c in categories if c in selected_categories], fill_value=0
            )
            filtered_total = len(filtered)
            filtered_top = filtered_counts.idxmax() if filtered_total else "—"
            filtered_share = (filtered_counts.max() / filtered_total * 100) if filtered_total else 0

            # KPI карточкалары
            st.markdown("### Негізгі көрсеткіштер")
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Жаңалықтар саны", f"{filtered_total:,}".replace(",", " "))
            k2.metric("Санаттар саны", str(filtered[category_col].nunique()))
            k3.metric("Ең көп таралған санат", filtered_top)
            k4.metric("Оның үлесі", f"{filtered_share:.1f}%")
            st.caption(f"Дереккөз файлы: {data_label} · Бастапқы жазбалар: {len(data)}")

            if filtered_total == 0:
                st.warning("Таңдалған сүзгілер бойынша жаңалық табылмады. Сүзгілерді өзгертіңіз.")
            else:
                # Визуализациялар
                st.markdown("### Санаттардың таралуы")
                chart_left, chart_right = st.columns([1.05, 1.35])

                chart_data = filtered_counts.reset_index()
                chart_data.columns = ["Санат", "Жаңалық саны"]
                chart_data["Үлесі"] = chart_data["Жаңалық саны"] / filtered_total * 100

                with chart_left:
                    donut = px.pie(
                        chart_data,
                        names="Санат",
                        values="Жаңалық саны",
                        hole=0.62,
                        color_discrete_sequence=px.colors.qualitative.Set2
                    )
                    donut.update_traces(
                        textposition="outside",
                        textinfo="percent+label",
                        hovertemplate="%{label}<br>Жаңалық саны: %{value}<br>Үлесі: %{percent}<extra></extra>"
                    )
                    donut.update_layout(
                        title="Жалпы үлестірім",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font_color="#dbeafe",
                        showlegend=False,
                        margin=dict(t=55, b=25, l=25, r=25),
                        height=390
                    )
                    donut.add_annotation(
                        text=f"{filtered_total}<br><span style='font-size:12px'>жаңалық</span>",
                        x=0.5, y=0.5, showarrow=False,
                        font=dict(size=23, color="#ffffff")
                    )
                    st.plotly_chart(donut, use_container_width=True)

                with chart_right:
                    bar = px.bar(
                        chart_data,
                        x="Санат",
                        y="Жаңалық саны",
                        color="Санат",
                        text="Жаңалық саны",
                        color_discrete_sequence=px.colors.qualitative.Set2
                    )
                    bar.update_traces(
                        textposition="outside",
                        hovertemplate="%{x}<br>Жаңалық саны: %{y}<extra></extra>"
                    )
                    bar.update_layout(
                        title="Санаттар бойынша жаңалық саны",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font_color="#dbeafe",
                        showlegend=False,
                        xaxis_title="",
                        yaxis_title="Жаңалық саны",
                        yaxis=dict(gridcolor="rgba(148,163,184,0.16)", rangemode="tozero"),
                        margin=dict(t=55, b=35, l=20, r=20),
                        height=390
                    )
                    st.plotly_chart(bar, use_container_width=True)

                # Рейтинг және құрылым
                st.markdown("### Санаттар рейтингі")
                rank_data = chart_data.sort_values("Жаңалық саны", ascending=False).reset_index(drop=True)
                rank_data.insert(0, "Орын", rank_data.index + 1)
                rank_data["Үлесі"] = rank_data["Үлесі"].map(lambda x: f"{x:.1f}%")
                st.dataframe(
                    rank_data[["Орын", "Санат", "Жаңалық саны", "Үлесі"]],
                    use_container_width=True,
                    hide_index=True
                )

                # Таңдалған категория бойынша толық ақпарат
                st.markdown("### Санат туралы толық ақпарат")
                detail_category = st.selectbox(
                    "Санатты таңдаңыз",
                    options=[c for c in categories if c in selected_categories],
                    key="dashboard_detail_category"
                )
                detail = filtered[filtered[category_col] == detail_category]
                detail_count = len(detail)
                detail_percent = detail_count / filtered_total * 100 if filtered_total else 0
                d1, d2, d3 = st.columns(3)
                d1.metric("Таңдалған санат", detail_category)
                d2.metric("Жаңалық саны", str(detail_count))
                d3.metric("Сүзілген деректердегі үлесі", f"{detail_percent:.1f}%")

                display_cols = [c for c in [title_col, date_col, region_col, source_col] if c]
                if not display_cols and text_col:
                    display_cols = [text_col]
                if display_cols:
                    st.dataframe(
                        detail[display_cols].fillna("—"),
                        use_container_width=True,
                        hide_index=True
                    )
                if text_col:
                    st.markdown("#### Жаңалық мәтінін қарау")
                    detail_options = detail.index.tolist()
                    def make_news_label(idx):
                        row = data.loc[idx]
                        title = str(row[title_col]) if title_col and pd.notna(row[title_col]) else str(row[text_col])[:85]
                        return title[:110]
                    chosen_index = st.selectbox(
                        "Жаңалықты таңдаңыз",
                        options=detail_options,
                        format_func=make_news_label,
                        key="dashboard_news_detail"
                    )
                    st.write(str(data.loc[chosen_index, text_col]))

                # Жүктеп алу
                csv_bytes = filtered.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    "⬇ Сүзілген деректерді CSV форматында жүктеу",
                    data=csv_bytes,
                    file_name="filtered_news_dataset.csv",
                    mime="text/csv",
                    key="dashboard_download"
                )


# =========================================================
# FOOTER
# =========================================================

st.html("""
<div class="footer">
    <div class="footer-title">
        ЖОБАНЫ ӘЗІРЛЕГЕНДЕР
    </div>

    <div class="footer-names">
        Данагүл Асель Адина
    </div>

    <div class="footer-description">
        Халықаралық жаңалықтарды жіктеу және мазмұндық талдау жүйесі
    </div>
</div>
""")