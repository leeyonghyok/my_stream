import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = 'DejaVu Sans'

# ─── 페이지 설정 ───────────────────────────────────────
st.set_page_config(
    page_title="고객 이탈 예측 시스템",
    page_icon="📊",
    layout="wide"
)

# ─── 스타일 ────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0f1117; }
    .metric-card {
        background: linear-gradient(135deg, #1e2130, #2a2d3e);
        border-radius: 12px;
        padding: 20px;
        border-left: 4px solid #4f8ef7;
        margin-bottom: 10px;
    }
    .metric-title { color: #8b8fa8; font-size: 13px; }
    .metric-value { color: #ffffff; font-size: 28px; font-weight: bold; }
    .risk-high { color: #ff4b4b; font-weight: bold; }
    .risk-low  { color: #00c853; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ─── 사이드바 ──────────────────────────────────────────
with st.sidebar:
    st.title("📊 Churn Dashboard")
    st.markdown("---")
    mode = st.radio("모드 선택", ["👤 사용자 모드", "🔧 관리자 모드"])
    st.markdown("---")
    st.caption("본 시스템은 LightGBM 기반의 고객 이탈 예측 결과를 출력합니다.")

# ─── 더미 모델 예측 함수 ───────────────────────────────
def predict_churn(tenure, monthly, total, age, contract, gender, payment):
    score = 0.5
    if tenure < 12:   score += 0.2
    if monthly > 70:  score += 0.15
    if contract == "Month-to-month": score += 0.1
    if age < 30:      score += 0.05
    score = min(score, 0.99)
    return round(score, 2)

# ══════════════════════════════════════════════════════
# 사용자 모드
# ══════════════════════════════════════════════════════
if mode == "👤 사용자 모드":
    st.title("👤 사용자 모드 — 실시간 고객 이탈 위험도 예측")
    st.markdown("고객 정보를 입력하면 이탈 가능성을 실시간으로 예측합니다.")
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🧾 고객 기본 정보")
        age       = st.slider("나이 (Age)", 18, 80, 35)
        gender    = st.selectbox("성별 (Gender)", ["Male", "Female"])
        tenure    = st.slider("가입 기간 (Tenure, 개월)", 0, 72, 12)

    with col2:
        st.subheader("📋 계약 및 요금 정보")
        contract  = st.selectbox("계약 유형 (Contract)", ["Month-to-month", "One year", "Two year"])
        payment   = st.selectbox("결제 방법 (PaymentMethod)", ["Electronic check", "Mailed check", "Bank transfer", "Credit card"])
        monthly   = st.slider("월 요금 (MonthlyCharges)", 0, 120, 65)
        total     = st.number_input("총 요금 (TotalCharges)", min_value=0.0, value=float(monthly * tenure))

    st.markdown("---")

    if st.button("🔍 이탈 위험도 예측", use_container_width=True):
        prob = predict_churn(tenure, monthly, total, age, contract, gender, payment)
        label = "이탈 위험" if prob >= 0.5 else "유지 예상"
        color = "risk-high" if prob >= 0.5 else "risk-low"

        c1, c2, c3 = st.columns(3)
        c1.metric("이탈 확률", f"{prob*100:.1f}%")
        c2.metric("예측 결과", label)
        c3.metric("신뢰도", f"{abs(prob - 0.5)*200:.1f}%")

        # 게이지 차트
        fig, ax = plt.subplots(figsize=(6, 1))
        fig.patch.set_facecolor('#0f1117')
        ax.set_facecolor('#0f1117')
        ax.barh(0, 1, color='#2a2d3e', height=0.4)
        ax.barh(0, prob, color='#ff4b4b' if prob >= 0.5 else '#00c853', height=0.4)
        ax.set_xlim(0, 1)
        ax.axis('off')
        ax.set_title(f"이탈 확률: {prob*100:.1f}%", color='white', fontsize=13)
        st.pyplot(fig)
        plt.close()

        if prob >= 0.5:
            st.error("⚠️ 이탈 위험 고객입니다. 즉시 리텐션 조치가 필요합니다.")
        else:
            st.success("✅ 이탈 가능성이 낮습니다. 현재 서비스를 유지하세요.")

# ══════════════════════════════════════════════════════
# 관리자 모드
# ══════════════════════════════════════════════════════
else:
    st.title("🔧 관리자 모드 — 모델 성능 및 고객 현황")
    st.markdown("---")

    # 더미 데이터 생성
    np.random.seed(42)
    n = 200
    df = pd.DataFrame({
        "Age":            np.random.randint(18, 75, n),
        "Tenure":         np.random.randint(0, 72, n),
        "MonthlyCharges": np.random.uniform(20, 120, n).round(2),
        "Churn":          np.random.choice(["Yes", "No"], n, p=[0.27, 0.73]),
        "Contract":       np.random.choice(["Month-to-month","One year","Two year"], n)
    })

    # 요약 지표
    total     = len(df)
    churned   = (df["Churn"] == "Yes").sum()
    churn_rate = churned / total * 100

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("전체 고객 수",   f"{total:,}명")
    c2.metric("이탈 고객 수",   f"{churned:,}명")
    c3.metric("이탈률",         f"{churn_rate:.1f}%")
    c4.metric("평균 월 요금",   f"${df['MonthlyCharges'].mean():.1f}")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 계약 유형별 이탈 현황")
        ct = df.groupby(["Contract", "Churn"]).size().unstack(fill_value=0)
        fig, ax = plt.subplots(figsize=(5, 3))
        fig.patch.set_facecolor('#1e2130')
        ax.set_facecolor('#1e2130')
        ct.plot(kind='bar', ax=ax, color=['#00c853','#ff4b4b'], edgecolor='none')
        ax.tick_params(colors='white')
        ax.set_xlabel("계약 유형", color='white')
        ax.set_ylabel("고객 수", color='white')
        ax.set_title("계약 유형별 이탈", color='white')
        ax.legend(["유지","이탈"], facecolor='#2a2d3e', labelcolor='white')
        plt.xticks(rotation=15)
        st.pyplot(fig)
        plt.close()

    with col2:
        st.subheader("📈 월 요금 분포")
        fig, ax = plt.subplots(figsize=(5, 3))
        fig.patch.set_facecolor('#1e2130')
        ax.set_facecolor('#1e2130')
        for label, color in [("Yes","#ff4b4b"),("No","#4f8ef7")]:
            ax.hist(df[df["Churn"]==label]["MonthlyCharges"],
                    bins=20, alpha=0.7, color=color, label=label, edgecolor='none')
        ax.tick_params(colors='white')
        ax.set_xlabel("월 요금 ($)", color='white')
        ax.set_ylabel("고객 수", color='white')
        ax.set_title("이탈 여부별 월 요금 분포", color='white')
        ax.legend(["이탈","유지"], facecolor='#2a2d3e', labelcolor='white')
        st.pyplot(fig)
        plt.close()

    st.markdown("---")
    st.subheader("📋 고객 데이터 샘플")
    st.dataframe(df.head(20), use_container_width=True)
