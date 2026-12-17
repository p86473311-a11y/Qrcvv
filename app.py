import streamlit as st
import FinanceDataReader as fdr
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

st.set_page_config(page_title="내 국내주식 차트", layout="wide")
st.title("📈 나만의 국내주식 차트")

col1, col2 = st.columns([2, 1])
with col1:
    ticker = st.text_input("종목코드 (예: 005930 삼성전자, 000660 SK하이닉스)", value="005930")
with col2:
    months = st.selectbox("조회 기간", [3, 6, 12, 24], index=1, format_func=lambda x: f"최근 {x}개월")

st.write("**이동평균선 표시**")
c1, c2, c3 = st.columns(3)
show_ma5 = c1.checkbox("5일선", value=True)
show_ma20 = c2.checkbox("20일선", value=True)
show_ma60 = c3.checkbox("60일선", value=True)

if ticker:
    try:
        end_date = datetime.today()
        start_date = end_date - timedelta(days=months * 31)
        df = fdr.DataReader(ticker.strip(), start_date, end_date)

        if df.empty:
            st.error("데이터를 찾을 수 없습니다. 6자리 종목코드를 다시 확인해 주세요.")
        else:
            df["MA5"] = df["Close"].rolling(window=5).mean()
            df["MA20"] = df["Close"].rolling(window=20).mean()
            df["MA60"] = df["Close"].rolling(window=60).mean()

            last_close = int(df["Close"].iloc[-1])
            prev_close = int(df["Close"].iloc[-2]) if len(df) > 1 else last_close
            diff = last_close - prev_close
            pct = (diff / prev_close) * 100 if prev_close else 0

            st.metric(label=f"종목코드 {ticker.strip()} 최근 종가", value=f"{last_close:,}원", delta=f"{diff:+,}원 ({pct:+.2f}%)")

            fig = make_subplots(
                rows=2, cols=1, shared_xaxes=True,
                vertical_spacing=0.05, row_heights=[0.75, 0.25]
            )

            fig.add_trace(
                go.Candlestick(
                    x=df.index,
                    open=df["Open"], high=df["High"],
                    low=df["Low"], close=df["Close"],
                    increasing_line_color="red", decreasing_line_color="blue",
                    name="캔들"
                ),
                row=1, col=1
            )

            if show_ma5:
                fig.add_trace(go.Scatter(x=df.index, y=df["MA5"], line=dict(color="green", width=1.2), name="5일선"), row=1, col=1)
            if show_ma20:
                fig.add_trace(go.Scatter(x=df.index, y=df["MA20"], line=dict(color="orange", width=1.5), name="20일선"), row=1, col=1)
            if show_ma60:
                fig.add_trace(go.Scatter(x=df.index, y=df["MA60"], line=dict(color="purple", width=1.5), name="60일선"), row=1, col=1)

            colors = ["red" if close >= open_ else "blue" for close, open_ in zip(df["Close"], df["Open"])]
            fig.add_trace(
                go.Bar(x=df.index, y=df["Volume"], marker_color=colors, name="거래량"),
                row=2, col=1
            )

            fig.update_layout(
                xaxis_rangeslider_visible=False,
                height=520,
                margin=dict(l=10, r=10, t=20, b=10),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )

            st.plotly_chart(fig, use_container_width=True)

            with st.expander("최근 10일 시세 표 보기"):
                st.dataframe(df[["Open", "High", "Low", "Close", "Volume"]].tail(10).sort_index(ascending=False))

    except Exception as e:
        st.error(f"오류가 발생했습니다: {e}")
