import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import joblib

# 페이지 설정
st.set_page_config(
    page_title="방울토마토 착과율 예측",
    page_icon="🍅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS (배경 및 디자인)
st.markdown("""
<style>
    .stApp,
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(at 20% 30%, #ff8a80 0%, transparent 50%),
            radial-gradient(at 80% 20%, #ffb74d 0%, transparent 50%),
            radial-gradient(at 60% 80%, #81c784 0%, transparent 50%),
            radial-gradient(at 30% 70%, #ba68c8 0%, transparent 50%),
            linear-gradient(135deg, #1a1a2e 0%, #16213e 100%) !important;
        background-attachment: fixed !important;
    }

    [data-testid="stHeader"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"],
    .main,
    .block-container {
        background: transparent !important;
    }

    .blob-container {
        position: fixed; top: 0; left: 0;
        width: 100vw; height: 100vh;
        pointer-events: none; z-index: 0; overflow: hidden;
    }
    .blob1 {
        position: absolute; top: -10%; left: -10%;
        width: 60vw; height: 60vh;
        background: radial-gradient(circle, rgba(255, 138, 128, 0.5) 0%, transparent 70%);
        border-radius: 50%; filter: blur(60px);
        animation: float1 20s ease-in-out infinite;
    }
    .blob2 {
        position: absolute; bottom: -10%; right: -10%;
        width: 70vw; height: 70vh;
        background: radial-gradient(circle, rgba(129, 199, 132, 0.4) 0%, transparent 70%);
        border-radius: 50%; filter: blur(80px);
        animation: float2 25s ease-in-out infinite;
    }
    @keyframes float1 {
        0%, 100% { transform: translate(0, 0) scale(1); }
        50% { transform: translate(20vw, 30vh) scale(1.2); }
    }
    @keyframes float2 {
        0%, 100% { transform: translate(0, 0) scale(1); }
        50% { transform: translate(-20vw, -20vh) scale(1.3); }
    }

    .main .block-container { position: relative; z-index: 2; }

    .title-card {
        position: relative;
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(30px) saturate(180%);
        -webkit-backdrop-filter: blur(30px) saturate(180%);
        padding: 3rem 2.5rem; border-radius: 28px;
        border: 1px solid rgba(255, 255, 255, 0.18);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.5);
        margin-bottom: 2rem; text-align: center; overflow: hidden;
    }
    .title-card::before {
        content: ''; position: absolute;
        top: -50%; left: -50%; width: 200%; height: 200%;
        background: linear-gradient(115deg, transparent 30%, rgba(255,255,255,0.25) 45%, rgba(255,255,255,0.4) 50%, rgba(255,255,255,0.25) 55%, transparent 70%);
        animation: shimmer 8s ease-in-out infinite; pointer-events: none;
    }
    @keyframes shimmer {
        0%, 100% { transform: translateX(-30%) translateY(-30%) rotate(0deg); }
        50% { transform: translateX(0%) translateY(0%) rotate(15deg); }
    }
    .title-card h1 {
        color: white !important; font-size: 2.7rem; margin: 0;
        font-weight: 800; text-shadow: 0 2px 20px rgba(0,0,0,0.3);
        position: relative; z-index: 1;
    }
    .title-card p {
        color: rgba(255,255,255,0.9) !important; font-size: 1.1rem;
        margin-top: 0.8rem; position: relative; z-index: 1;
    }

    .input-card {
        position: relative;
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px) saturate(180%);
        -webkit-backdrop-filter: blur(20px) saturate(180%);
        padding: 1rem 1.5rem; border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 4px 24px rgba(0,0,0,0.2), inset 0 1px 0 rgba(255,255,255,0.4);
        margin-bottom: 0.5rem; overflow: hidden;
    }
    .input-card::before {
        content: ''; position: absolute; top: 0;
        left: 10%; right: 10%; height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.8), transparent);
    }
    .input-card strong {
        color: white !important; text-shadow: 0 1px 8px rgba(0,0,0,0.3); font-size: 1.05rem;
    }

    .info-card {
        position: relative;
        background: rgba(129, 199, 132, 0.18);
        backdrop-filter: blur(20px) saturate(180%);
        -webkit-backdrop-filter: blur(20px) saturate(180%);
        padding: 1.5rem; border-radius: 18px;
        border: 1px solid rgba(129, 199, 132, 0.35);
        box-shadow: 0 4px 24px rgba(0,0,0,0.2), inset 0 1px 0 rgba(255,255,255,0.4);
        color: white; margin-bottom: 1rem; overflow: hidden;
    }
    .info-card::before {
        content: ''; position: absolute; top: 0; left: 0; right: 0; height: 50%;
        background: linear-gradient(180deg, rgba(255,255,255,0.15), transparent);
        pointer-events: none;
    }
    .info-card h3 { color: white !important; margin-top: 0; text-shadow: 0 1px 8px rgba(0,0,0,0.3); position: relative; z-index: 1; }
    .info-card p { color: rgba(255,255,255,0.9) !important; position: relative; z-index: 1; }

    .result-card {
        position: relative;
        background: linear-gradient(135deg, rgba(255,107,107,0.45), rgba(238,90,82,0.35));
        backdrop-filter: blur(30px) saturate(200%);
        -webkit-backdrop-filter: blur(30px) saturate(200%);
        padding: 2.2rem; border-radius: 24px; text-align: center; color: white;
        border: 1px solid rgba(255,255,255,0.3);
        box-shadow: 0 8px 40px rgba(250,82,82,0.4), inset 0 1px 0 rgba(255,255,255,0.5);
        margin-top: 1.5rem; overflow: hidden;
    }
    .result-card::before {
        content: ''; position: absolute; top: 0; left: 0; right: 0; height: 60%;
        background: linear-gradient(180deg, rgba(255,255,255,0.25), transparent);
        border-radius: 24px 24px 0 0; pointer-events: none;
    }
    .result-card::after {
        content: ''; position: absolute; top: -50%; left: -100%; width: 80%; height: 200%;
        background: linear-gradient(115deg, transparent, rgba(255,255,255,0.4), transparent);
        animation: lightSweep 4s ease-in-out infinite; pointer-events: none;
    }
    @keyframes lightSweep {
        0% { left: -100%; } 50%, 100% { left: 200%; }
    }
    .result-card h2 {
        color: white !important; font-size: 3.2rem; margin: 0.5rem 0;
        font-weight: 800; text-shadow: 0 2px 20px rgba(0,0,0,0.4);
        position: relative; z-index: 1;
    }
    .result-card p {
        color: white !important; font-size: 1.1rem; margin: 0;
        text-shadow: 0 1px 10px rgba(0,0,0,0.3); position: relative; z-index: 1;
    }

    .stButton > button {
        background: linear-gradient(135deg, rgba(255,107,107,0.7), rgba(238,90,82,0.6)) !important;
        backdrop-filter: blur(20px) saturate(180%);
        -webkit-backdrop-filter: blur(20px) saturate(180%);
        color: white !important;
        border: 1px solid rgba(255,255,255,0.3) !important;
        padding: 0.85rem 2rem !important; border-radius: 30px !important;
        font-size: 1.1rem !important; font-weight: 700 !important; width: 100% !important;
        box-shadow: 0 6px 24px rgba(255,107,107,0.4), inset 0 1px 0 rgba(255,255,255,0.5) !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(255,107,107,0.6), inset 0 1px 0 rgba(255,255,255,0.6) !important;
    }

    section[data-testid="stSidebar"] {
        background: rgba(20, 20, 40, 0.7) !important;
        backdrop-filter: blur(30px) saturate(180%);
        -webkit-backdrop-filter: blur(30px) saturate(180%);
        border-right: 1px solid rgba(255,255,255,0.1);
    }
    section[data-testid="stSidebar"] * { color: white !important; }

    .metric-box {
        position: relative;
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(20px) saturate(180%);
        -webkit-backdrop-filter: blur(20px) saturate(180%);
        padding: 1.2rem 1rem; border-radius: 16px; text-align: center;
        border: 1px solid rgba(255,255,255,0.2);
        box-shadow: 0 4px 20px rgba(0,0,0,0.2), inset 0 1px 0 rgba(255,255,255,0.4);
        overflow: hidden; transition: transform 0.3s ease;
    }
    .metric-box:hover { transform: translateY(-3px); }
    .metric-box::before {
        content: ''; position: absolute; top: 0; left: 0; right: 0; height: 40%;
        background: linear-gradient(180deg, rgba(255,255,255,0.15), transparent);
        pointer-events: none;
    }
    .metric-box .icon { font-size: 2rem; position: relative; z-index: 1; }
    .metric-box .label { color: rgba(255,255,255,0.7) !important; font-size: 0.85rem; margin-top: 0.3rem; position: relative; z-index: 1; }
    .metric-box .value {
        color: white !important; font-size: 1.4rem; font-weight: 700;
        text-shadow: 0 1px 10px rgba(0,0,0,0.3); position: relative; z-index: 1;
    }

    .main h1, .main h2, .main h3, .main h4,
    .main p, .main label, .main span,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3 {
        color: white !important;
    }
    .main h3 { text-shadow: 0 1px 10px rgba(0,0,0,0.4); font-weight: 700; }

    .stSlider label, .stSlider label p { color: white !important; }

    .empty-box {
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(20px) saturate(180%);
        -webkit-backdrop-filter: blur(20px) saturate(180%);
        padding: 2.5rem 2rem; border-radius: 18px; text-align: center;
        border: 1.5px dashed rgba(255,255,255,0.25);
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.2);
    }
    .empty-box p { color: rgba(255,255,255,0.75) !important; margin-top: 1rem; }

    [data-testid="stAlert"] {
        background: rgba(255,255,255,0.1) !important;
        backdrop-filter: blur(20px) saturate(180%);
        -webkit-backdrop-filter: blur(20px) saturate(180%);
        border: 1px solid rgba(255,255,255,0.2) !important;
        border-radius: 14px !important;
    }
    [data-testid="stAlert"] * { color: white !important; }
</style>

<div class="blob-container">
    <div class="blob1"></div>
    <div class="blob2"></div>
</div>
""", unsafe_allow_html=True)

# 굴러다니는 토마토 + 터지는 효과 (JS)
components.html("""
<script>
(function() {
    const doc = window.parent.document;
    if (doc.getElementById('tomato-playground')) return;

    const layer = doc.createElement('div');
    layer.id = 'tomato-playground';
    layer.style.cssText = `
        position: fixed; top: 0; left: 0;
        width: 100vw; height: 100vh;
        pointer-events: none;
        z-index: 1;
        overflow: hidden;
    `;
    doc.body.appendChild(layer);

    function randRange(a, b) { return a + Math.random() * (b - a); }

    function spawnTomato() {
        const t = doc.createElement('div');
        t.textContent = '🍅';
        const size = randRange(36, 60);
        const startX = randRange(5, 90);
        const startY = randRange(10, 85);
        t.style.cssText = `
            position: absolute;
            left: ${startX}vw;
            top: ${startY}vh;
            font-size: ${size}px;
            pointer-events: auto;
            cursor: pointer;
            user-select: none;
            filter: drop-shadow(0 6px 12px rgba(0,0,0,0.4));
            will-change: transform;
            transition: transform 0.1s ease;
        `;

        const keyframes = [];
        let rot = 0;
        for (let k = 0; k <= 6; k++) {
            rot += randRange(180, 360) * (Math.random() < 0.5 ? -1 : 1);
            keyframes.push({
                transform: `translate(${randRange(-150, 150)}px, ${randRange(-100, 100)}px) rotate(${rot}deg)`
            });
        }
        keyframes.push({ transform: keyframes[0].transform });
        t.animate(keyframes, {
            duration: randRange(25000, 40000),
            iterations: Infinity,
            easing: 'ease-in-out'
        });

        t.addEventListener('mouseenter', () => { t.style.transform = 'scale(1.2)'; });
        t.addEventListener('mouseleave', () => { t.style.transform = 'scale(1)'; });

        t.addEventListener('click', (e) => {
            const rect = t.getBoundingClientRect();
            const cx = rect.left + rect.width / 2;
            const cy = rect.top + rect.height / 2;
            explode(cx, cy, size);
            t.remove();
            setTimeout(spawnTomato, randRange(800, 1800));
        });

        layer.appendChild(t);
    }

    function explode(x, y, baseSize) {
        const chunkCount = 14;
        for (let i = 0; i < chunkCount; i++) {
            const p = doc.createElement('div');
            const psize = randRange(6, 16);
            const colors = ['#e53935', '#c62828', '#ff5252', '#d32f2f', '#b71c1c'];
            p.style.cssText = `
                position: fixed;
                left: ${x}px; top: ${y}px;
                width: ${psize}px; height: ${psize}px;
                background: ${colors[Math.floor(Math.random()*colors.length)]};
                border-radius: ${randRange(40, 50)}% ${randRange(40, 50)}% ${randRange(40, 50)}% ${randRange(40, 50)}%;
                pointer-events: none;
                z-index: 9999;
                box-shadow: 0 2px 6px rgba(180,0,0,0.5), inset 1px 1px 2px rgba(255,255,255,0.4);
                will-change: transform, opacity;
            `;
            doc.body.appendChild(p);

            const angle = (Math.PI * 2 * i) / chunkCount + randRange(-0.3, 0.3);
            const vel = randRange(80, 220);
            const dx = Math.cos(angle) * vel;
            const dyUp = Math.sin(angle) * vel - randRange(40, 120);
            const dyDown = dyUp + randRange(200, 400);

            p.animate([
                { transform: 'translate(0,0) rotate(0deg)', opacity: 1 },
                { transform: `translate(${dx*0.5}px, ${dyUp}px) rotate(${randRange(-180,180)}deg)`, opacity: 1, offset: 0.4 },
                { transform: `translate(${dx}px, ${dyDown}px) rotate(${randRange(-360,360)}deg)`, opacity: 0 }
            ], {
                duration: randRange(900, 1300),
                easing: 'cubic-bezier(0.25, 0.8, 0.4, 1)',
                fill: 'forwards'
            });
            setTimeout(() => p.remove(), 1400);
        }

        const splash = doc.createElement('div');
        splash.style.cssText = `
            position: fixed;
            left: ${x - baseSize/2}px; top: ${y - baseSize/2}px;
            width: ${baseSize}px; height: ${baseSize}px;
            background: radial-gradient(circle, rgba(229,57,53,0.6), transparent 70%);
            border-radius: 50%;
            pointer-events: none;
            z-index: 998;
        `;
        doc.body.appendChild(splash);
        splash.animate([
            { transform: 'scale(0.3)', opacity: 1 },
            { transform: 'scale(2.5)', opacity: 0 }
        ], { duration: 500, easing: 'ease-out', fill: 'forwards' });
        setTimeout(() => splash.remove(), 550);
    }

    for (let i = 0; i < 6; i++) spawnTomato();
})();
</script>
""", height=0)

# 헤더 영역
st.markdown("""
<div class="title-card">
    <h1> 🍅 방울토마토 착과율 예측 시스템</h1>
    <p>스마트팜 환경 데이터 기반 AI 예측 모델 · Random Forest</p>
</div>
""", unsafe_allow_html=True)

# 사이드바 설정
with st.sidebar:
    st.markdown("### 📝 프로젝트 소개")
    st.markdown("""
    **방울토마토 재배를 위한 최적의 환경 예측**

    충청남도 단동 대규모 스마트팜 시설원예 생육 데이터를 기반으로
    랜덤포레스트 알고리즘을 활용하여 착과율을 예측합니다.
    """)
    st.markdown("---")
    st.markdown("### 📊 모델 정보")
    st.markdown("""
    - **알고리즘**: Random Forest Regressor
    - **입력 변수**: 내부온도, 내부습도 (2개 변수)
    - **예측 대상**: 착과율 (%)
    - **데이터 출처**: 공공데이터포털
    """)
    st.markdown("---")
    st.markdown("### 💡 최적 환경 가이드")
    st.markdown("""
    - 🌡️ **내부온도**: 13.4 ~ 14.8 ℃
    - 💧 **내부습도**: 88.8 ~ 92.2 %
    """)
    st.markdown("---")
    st.markdown("🎯 **TIP**: 배경의 토마토를 클릭해보세요!")

col1, col2 = st.columns([1.3, 1])

# 왼쪽 컬럼: 사용자 입력값 조절
with col1:
    st.markdown("### ⚙️ 환경 변수 입력")

    st.markdown('<div class="input-card"><strong>🌡️ 내부온도 (℃)</strong></div>', unsafe_allow_html=True)
    temp = st.slider("내부온도", 10.0, 40.0, 24.0, 0.1, label_visibility="collapsed")

    st.markdown('<div class="input-card"><strong>💧 내부습도 (%)</strong></div>', unsafe_allow_html=True)
    humidity = st.slider("내부습도", 30.0, 100.0, 80.0, 0.1, label_visibility="collapsed")

    st.markdown("### 📌 현재 입력값")
    m1, m2 = st.columns(2)
    with m1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="icon">🌡️</div>
            <div class="value">{temp}℃</div>
            <div class="label">내부온도</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="icon">💧</div>
            <div class="value">{humidity}%</div>
            <div class="label">내부습도</div>
        </div>
        """, unsafe_allow_html=True)

# 오른쪽 컬럼: AI 예측 결과 출력
with col2:
    st.markdown("### 🧠 AI 예측")
    st.markdown("""
    <div class="info-card">
        <h3> 어떻게 작동하나요?</h3>
        <p style="margin: 0;">
        민기님이 학습시킨 랜덤포레스트 모델이 입력한 온·습도 환경 조건에서의 방울토마토 착과율을 실시간으로 계산합니다.
        </p>
    </div>
    """, unsafe_allow_html=True)

    predict_btn = st.button("🚀 착과율 예측하기")

    if predict_btn:
        try:
            # 1. 모델 피클 파일 로드
            model = joblib.load("tomato data.pkl")
            
            # 2. 데이터프레임 형식으로 입력 데이터 가공
            input_data = pd.DataFrame(
                [[temp, humidity]],
                columns=['내부온도', '내부습도']
            )
            prediction = model.predict(input_data)[0]

            # 모델 출력값이 0~1 비율인 경우 % 단위로 변환
            if prediction <= 1.0:
                prediction = prediction * 100

            st.markdown(f"""
            <div class="result-card">
                <p>📊 AI 예측 착과율</p>
                <h2>{prediction:.1f}%</h2>
                <p>입력하신 환경에서의 예상 결과입니다</p>
            </div>
            """, unsafe_allow_html=True)

            st.progress(min(max(prediction / 100, 0.0), 1.0))

            if prediction >= 80:
                st.success("🟢 매우 우수한 재배 환경입니다! 최고의 결실이 기대됩니다.")
            elif prediction >= 60:
                st.info("🟡 양호한 재배 환경입니다. 조금 더 세밀하게 조절해보세요.")
            elif prediction >= 40:
                st.warning("🟠 환경 개선이 요망됩니다. 환기나 가습 상태를 점검하세요.")
            else:
                st.error("🔴 재배 환경을 크게 개선해야 합니다. 착과율 저하 위험 구역입니다.")
                
        except FileNotFoundError:
            st.error("❌ 파일 에러: `토마토 데이터.pkl` 파일이 소스코드 파일(`app.py`)과 같은 폴더에 있는지 확인해주세요.")
        except Exception as e:
            st.error(f"❌ 예측 중 오류가 발생했습니다: {e}")
    else:
        st.markdown("""
        <div class="empty-box">
            <div style="font-size: 3rem;">📊</div>
            <p>
                왼쪽에서 환경 변수를 조정한 후<br>
                <strong style="color: white;">🚀 착과율 예측하기</strong> 버튼을 눌러주세요
            </p>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")
st.markdown("""
<div style="text-align: center; color: rgba(255,255,255,0.6); padding: 1rem;">
     방울토마토 착과율 예측 시스템 | Powered by Random Forest & Streamlit
</div>
""", unsafe_allow_html=True)