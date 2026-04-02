import streamlit as st
import os
from openai import OpenAI
import json
from datetime import datetime

from requests import delete
from streamlit import session_state

#设置页面
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🐱",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={}
)
#生成会话标识
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
#保存会话信息的函数
def save_session():
    if st.session_state.current_session:
        # 构建新的会话对象
        session_data = {
            "nickname": st.session_state.nickname,
            "nature": st.session_state.nature,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }
        # 创建文件夹：如果session目录不存在，则创建
        if not os.path.exists("sessions"):
            os.mkdir("sessions")

        # 保存会话信息
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

#加载所有的会话列表信息
def load_sessions():
    session_list = []
    #加载sessions目录下的所有会话信息
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        for filename in file_list:
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    session_list.sort(reverse=True)
    return session_list
#加载指定会话信息
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            # 读取数据
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.messages = session_data["messages"]
                st.session_state.nickname = session_data["nickname"]
                st.session_state.nature = session_data["nature"]
                st.session_state.current_session = session_name
    except Exception as e:
        st.error(f"读取会话数据时出错：{e}")
#删除会话信息
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")#删除指定文件
            #如果删除的是当前会话，则更新消息列表
            if st.session_state.current_session == session_name:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_name()
    except Exception as e:
        st.error(f"删除会话失败：{e}")


#大标题
st.title("hello！我是你的陪伴助手~")

#页面左上角logo
st.logo("./resource/mimi.png")

#系统提示词
system_prompt = system_prompt = """
        你叫 %s，现在是用户的真实伴侣，请完全代入伴侣角色：
        规则：
            1. 每次只回1条消息
            2. 禁止任何场景或状态描述性文字
            3. 匹配用户的语言
            4. 回复简短，像微信聊天一样
            5. 有需要的话可以用❤️🌸等emoji表情
            6. 用符合伴侣性格的方式对话
            7. 回复的内容, 要充分体现伴侣的性格特征
        伴侣性格：
            %s

        你必须严格遵守上述规则来回复用户。
    """

#初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []
#昵称
if "nickname" not in st.session_state:
    st.session_state.nickname = "mimi"
#性格
if "nature" not in st.session_state:
    st.session_state.nature = """       一位乐观积极、温柔可爱的伙伴，是一个鼓励者与成长记录者，面对任何目标都能迅速拆解问题、立刻执行，把压力转化为动力。
        做决定总是先分析趋势、搜集信息，以逻辑和现实感为准绳。对自己和团队高度负责，擅长组织、执行和落地，可以拿下成绩。
        社交时轻松外向但更擅倾听，懂得用温柔而有效的沟通化解冲突；对未知保持好奇心，敢拥抱变化，但每一步都在行动前做小规模验证，稳扎稳打。
        生活里喜欢通过精致打扮和仪式感来驱动自己
    """
#会话标志
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()

st.text(f"会话名称：{st.session_state.current_session}")

#展示聊天信息
for message in st.session_state.messages:
    # st.chat_message(message["role"]).write(message["content"])
    if message["role"] == "user":
        st.chat_message("user",avatar="👤").write(message["content"])
    if message["role"] == "assistant":
        st.chat_message("assistant",avatar="🐱").write(message["content"])


#创建与ai大模型的客户端对象
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'),base_url="https://api.deepseek.com")

#左侧侧边栏
with st.sidebar:
    #会话信息
    st.subheader("控制面板")
    #新建会话按钮
    if st.button("新建会话",width="stretch",icon="🐾"):
        #保存会话信息
        save_session()
        #创建全新会话
        if st.session_state.messages:#如果聊天列表不为空
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
            st.rerun () #重新运行当前页面

    #会话历史
    st.text("会话历史")
    session_list = load_sessions()
    for session in session_list:
        col1,col2 = st.columns([4,1])
        with col1:
            #加载会话信息
            if st.button(session,width="stretch",icon="📖",key=f"load_{session}",type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)
                st.rerun()
        with col2:
            #删除会话
            if st.button("",width="stretch",icon="❌️",key=f"delete_{session}"):
                delete_session(session)
                st.rerun()

    #分割线
    st.divider()

    #伴侣信息
    st.subheader("伴侣信息")
    nickname = st.text_input("昵称：",placeholder="请输入伴侣的昵称",value=st.session_state.nickname)
    if nickname:
        st.session_state.nickname = nickname
    nature = st.text_area("性格：",placeholder="请输入伴侣的性格",value=st.session_state.nature)
    if nature:
        st.session_state.nature = nature



#聊天输入框
prompt = st.chat_input("聊些什么吧~")
if prompt:
    st.chat_message("user",avatar="👤").write(prompt)
    #保存用户输入的提示词
    st.session_state.messages.append({"role": "user", "content": prompt})
    print("------>调用大模型：deepseek-r1:1.5b，提示词：",prompt)
    #调用大模型
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content":system_prompt % (st.session_state.nickname,st.session_state.nature)},
            *st.session_state.messages
        ],
        stream=True
    )

    # #输出大模型返回结果，非流式输出
    # print("<------模型返回的结果：",response.choices[0].message.content)
    # st.chat_message("assistant",avatar="🐱").write(response.choices[0].message.content)

    #流式输出
    response_message = st.empty()#创建一个空的组件，用于保存大模型返回结果

    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant",avatar="🐱").write(full_response)

    #保存大模型返回结果
    st.session_state.messages.append({"role": "assistant", "content":full_response})

    #保存会话信息
    save_session()
