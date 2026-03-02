import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# --- 页面配置 ---
st.set_page_config(page_title="个人全维度监控看板", layout="wide")

# --- 模拟数据存储 (实际建议连接 Google Sheets) ---
if 'data' not in st.session_state:
    st.session_state.data = pd.DataFrame(columns=[
        "日期", "领域", "开始时间", "结束时间", "内容备注", "完成质量", "时长(h)"
    ])

# --- 侧边栏：录入系统 ---
st.sidebar.header("📊 进度录入")
date = st.sidebar.date_input("选择日期", datetime.now())
domain = st.sidebar.selectbox("任务领域", [
    "英语学习 (GRE/TOEFL)", 
    "化学实验进展", 
    "化学文献整理", 
    "套磁/背调/发邮件", 
    "运动与饮食健康", 
    "睡眠质量",
    "游戏时间控制"
])

t_start = st.sidebar.time_input("开始时间", datetime.now().replace(hour=9, minute=0))
t_end = st.sidebar.time_input("结束时间", datetime.now().replace(hour=10, minute=30))

# 计算时长
duration = (datetime.combine(date, t_end) - datetime.combine(date, t_start)).total_seconds() / 3600

content = st.sidebar.text_area("详细进展 (如：阅读了哪篇文献/发了几封邮件)")
quality = st.sidebar.slider("达成度/状态评分", 0, 100, 80)

if st.sidebar.button("同步至看板"):
    new_entry = {
        "日期": date, "领域": domain, "开始时间": t_start.strftime("%H:%M"),
        "结束时间": t_end.strftime("%H:%M"), "内容备注": content,
        "完成质量": quality, "时长(h)": round(duration, 2)
    }
    st.session_state.data = pd.concat([st.session_state.data, pd.DataFrame([new_entry])], ignore_index=True)
    st.sidebar.success("记录成功！")

# --- 主页面可视化 ---
st.title("🌟 个人平衡发展实时仪表盘")

# 顶部核心指标
c1, c2, c3, c4 = st.columns(4)
total_study = st.session_state.data[st.session_state.data['领域'] == "英语学习 (GRE/TOEFL)"]['时长(h)'].sum()
total_exp = st.session_state.data[st.session_state.data['领域'] == "化学实验进展"]['时长(h)'].sum()
game_time = st.session_state.data[st.session_state.data['领域'] == "游戏时间控制"]['时长(h)'].sum()

c1.metric("GRE总投入", f"{total_study} h")
c2.metric("实验总进度", f"{total_exp} h")
c3.metric("游戏时间", f"{game_time} h", delta="-控制目标: 1h" if game_time > 1 else "达标", delta_color="inverse" if game_time > 1 else "normal")
c4.metric("套磁效率", f"{quality}%")

# 可视化图表区
col_left, col_right = st.columns([2, 1])

with col_left:
    st.subheader("📅 时间段分布 (甘特图)")
    if not st.session_state.data.empty:
        # 简单转换时间格式用于展示
        df_plot = st.session_state.data.copy()
        df_plot['Start'] = df_plot.apply(lambda x: datetime.combine(x['日期'], datetime.strptime(x['开始时间'], "%H:%M").time()), axis=1)
        df_plot['End'] = df_plot.apply(lambda x: datetime.combine(x['日期'], datetime.strptime(x['结束时间'], "%H:%M").time()), axis=1)
        
        fig = px.timeline(df_plot, x_start="Start", x_end="End", y="领域", color="领域", 
                         hover_data=["内容备注"], title="今日/近期时间线管理")
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("暂无数据，请在左侧录入。")

with col_right:
    st.subheader("🕸️ 领域平衡雷达")
    # 模拟各领域的平均得分
    cats = ["英语", "实验", "文献", "套磁", "健康", "游戏控制", "睡眠"]
    # 实际应从 data 中计算各领域的 quality 均值
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
          r=[80, 70, 60, 90, 85, 40, 75], # 示例分值
          theta=cats, fill='toself', name='当前状态'
    ))
    fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])))
    st.plotly_chart(fig_radar, use_container_width=True)

# 数据表格详情
st.subheader("📋 详细记录表")
st.dataframe(st.session_state.data, use_container_width=True)