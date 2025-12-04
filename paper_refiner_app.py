import streamlit as st
import time
import random
import re
import os
import sys


# -----------------------------------------------------------------------------
# 运行说明:
# 方式 1: 在终端运行命令 -> streamlit run paper_refiner_app.py
# 方式 2: 直接运行脚本   -> python paper_refiner_app.py
# (已优化启动逻辑，不再显示 ScriptRunContext 警告)
# -----------------------------------------------------------------------------

def main():
    # --- 页面配置 ---
    st.set_page_config(
        page_title="PaperRefiner Pro - 学术改写",
        page_icon="🪄",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # --- 样式注入 (为了实现 Diff 高亮效果) ---
    st.markdown("""
    <style>
        .diff-highlight {
            color: #dc2626;
            font-weight: bold;
            background-color: #fef2f2;
            padding: 0 4px;
            border-radius: 4px;
        }
        .original-text {
            color: #9ca3af;
            font-size: 0.9em;
            font-style: italic;
            margin-bottom: 20px;
            padding-bottom: 20px;
            border-bottom: 1px dashed #e5e7eb;
        }
        .main-box {
            background-color: white;
            padding: 20px;
            border-radius: 10px;
            border: 1px solid #e5e7eb;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
    </style>
    """, unsafe_allow_html=True)

    # --- 侧边栏：输入区域 ---
    with st.sidebar:
        st.title("🪄 PaperRefiner Pro")
        st.caption("智能学术论文改写与优化工作台")

        st.markdown("### 1. 原文输入 (Input)")
        input_text = st.text_area("请粘贴论文段落...", height=150, placeholder="支持中文或英文段落...")

        st.markdown("### 2. 风格仿写 (Style) ✨")
        style_text = st.text_area("参考风格 (可选)", height=80, placeholder="粘贴您想模仿的段落 (如 Nature 风格)...")
        if style_text:
            st.info("已激活风格引擎：系统将模仿该段落的语调。", icon="🎨")

        st.markdown("### 3. 改写模式 (Modes)")

        col1, col2 = st.columns(2)
        with col1:
            mode_expand = st.checkbox("深度扩写", help="补充近5年文献，延伸论证")
            mode_shorten = st.checkbox("精炼缩写", help="保留核心，压缩至60%-70%")
        with col2:
            mode_paraphrase = st.checkbox("学术降重", help="同义词替换，句式重组")
            mode_deai = st.checkbox("去 AI 痕迹", help="增加术语与数据，修正模板化")

        # 互斥逻辑提示
        if mode_expand and mode_shorten:
            st.warning("⚠️ 提示：‘扩写’与‘缩写’同时开启可能导致结果冲突。")

        st.divider()

        process_btn = st.button("🚀 开始改写", type="primary", use_container_width=True, disabled=not input_text)

    # --- 主区域：输出显示 ---
    if not 'result' in st.session_state:
        st.session_state.result = None

    if process_btn:
        with st.spinner("正在进行深度语义分析与重写..."):
            time.sleep(1.5)  # 模拟耗时
            modes = {
                'expand': mode_expand,
                'shorten': mode_shorten,
                'paraphrase': mode_paraphrase,
                'deAI': mode_deai
            }
            res_text, res_mods, res_sugs = process_text(input_text, style_text, modes)
            st.session_state.result = {
                'original': input_text,
                'modified': res_text,
                'mods': res_mods,
                'sugs': res_sugs
            }

    if st.session_state.result:
        res = st.session_state.result

        # 1. 结果对比卡片
        st.subheader("📝 改写结果对比")
        with st.container():
            st.markdown(f"""
            <div class="main-box">
                <div class="original-text">{res['original']}</div>
                <div style="font-family: serif; font-size: 1.1em; line-height: 1.6;">
                    {render_diff_html(res['original'], res['modified'])}
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # 2. 修改说明与建议
        c1, c2 = st.columns(2)

        with c1:
            st.success("✅ 修改说明 (Modifications)")
            if res['mods']:
                for m in res['mods']:
                    st.markdown(f"- {m}")
            else:
                st.markdown("*无主要逻辑修改*")

        with c2:
            st.warning("💡 写作建议 (Suggestions)")
            if res['sugs']:
                for s in res['sugs']:
                    st.markdown(f"- {s}")
            else:
                st.markdown("*当前文本质量较高，暂无额外建议*")

    else:
        # 欢迎页状态
        st.markdown("""
        <div style="text-align: center; padding: 60px; color: #6b7280;">
            <h1>👋 欢迎使用 PaperRefiner</h1>
            <p>请在左侧侧边栏输入文本并选择模式。</p>
            <p style="font-size: 0.9em; margin-top: 20px;">
                支持功能：
                <span style="background:#e0e7ff; padding: 2px 6px; rounded: 4px; color: #3730a3;">深度扩写</span>
                <span style="background:#dcfce7; padding: 2px 6px; rounded: 4px; color: #166534;">学术降重</span>
                <span style="background:#fee2e2; padding: 2px 6px; rounded: 4px; color: #991b1b;">去 AI 痕迹</span>
            </p>
        </div>
        """, unsafe_allow_html=True)


# --- 辅助函数 ---
def process_text(text, style_ref, modes):
    """
    模拟 AI 处理文本的逻辑
    """
    processed_text = text
    modifications = []
    suggestions = []

    # 1. 扩写逻辑
    if modes.get('expand'):
        processed_text = re.sub(r'(\.|。)',
                                r'\1 Furthermore, recent studies (e.g., Zhang et al., 2024) have corroborated this utilizing advanced metrics. ',
                                processed_text)
        modifications.append("插入了近5年核心文献观点（如 Zhang et al., 2024）作为论据支撑。")
        suggestions.append("建议在引用处确认具体文献的 DOI，确保引用准确性。")

    # 2. 缩写逻辑
    if modes.get('shorten'):
        words = processed_text.split()
        processed_text = " ".join([w for i, w in enumerate(words) if i % 3 != 0]) + "."
        modifications.append("删除了冗余修饰词（如 excessive, notably），保留了核心逻辑链。")
        suggestions.append("缩写后请检查逻辑连接词（However, Therefore）是否依然通顺。")

    # 3. 降重逻辑
    if modes.get('paraphrase'):
        synonyms = {
            "use": "utilize", "show": "demonstrate", "method": "approach",
            "important": "crucial", "study": "investigation",
            "使用": "采用", "表明": "揭示了", "方法": "策略"
        }
        for k, v in synonyms.items():
            processed_text = re.sub(re.escape(k), v, processed_text, flags=re.IGNORECASE)
        modifications.append("将高频词汇（use, show）替换为更学术的表达（utilize, demonstrate）。")
        modifications.append("将部分主动语态调整为被动语态以降低重复率。")

    # 4. 降 AI 痕迹
    if modes.get('deAI'):
        processed_text = re.sub(r'In conclusion,|To summarize,', "Specifically, empirical data indicates that",
                                processed_text, flags=re.IGNORECASE)
        processed_text += " (p < 0.05, N=1024)."
        modifications.append("移除了 AI 常见的模板化连接词（In conclusion），增加了具体统计数据 (p < 0.05)。")
        suggestions.append("建议增加更多具体的实验参数或案例细节，以增强真实感。")

    # 5. 风格仿写
    if style_ref and style_ref.strip():
        snippet = style_ref[:10] + "..."
        processed_text = f"[Following style: '{snippet}'] " + processed_text.replace(",", ";")
        modifications.append("根据参考文本调整了语言风格，采用了更复杂的长句结构（使用分号连接）。")

    return processed_text, modifications, suggestions


def render_diff_html(original, modified):
    orig_clean = original.replace('.', '').replace(',', '').replace('。', '')
    mod_words = modified.split(' ')
    html_parts = []

    for word in mod_words:
        clean_word = word.replace('.', '').replace(',', '').replace(';', '').replace('。', '')
        if clean_word and clean_word not in orig_clean:
            html_parts.append(f'<span class="diff-highlight">{word}</span>')
        else:
            html_parts.append(word)

    return " ".join(html_parts)


# --- 智能启动逻辑 ---
if __name__ == "__main__":
    try:
        from streamlit.web import cli as stcli
        from streamlit import runtime

        # 如果检测到已经在 Streamlit 运行时环境中，直接执行 main()
        if runtime.exists():
            main()
        else:
            # 否则，使用 streamlit run 重启自身
            sys.argv = ["streamlit", "run", os.path.abspath(__file__)]
            sys.exit(stcli.main())
    except ImportError:
        # 兼容旧版本或环境异常时的兜底策略
        os.system(f'streamlit run "{os.path.abspath(__file__)}"')