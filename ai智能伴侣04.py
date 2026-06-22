from platform import system_alias
import datetime
import streamlit as st
import os
from openai import OpenAI
import json
print("----->重新执行此文件，渲染展示页面")
st.set_page_config(
    page_title="ai智伴侣",
    page_icon="🤖",
    #网页布局
    layout="wide",

    initial_sidebar_state="expanded",
    menu_items={}
)
#加载所有会话列表的信息
def load_sessions():
    sessions_list = []
    #加载sessions目录下的所有文件
    if os.path.exists("sessions"):
        file_list=os.listdir("sessions")
        for file in file_list:
            if file.endswith(".json"):
                sessions_list.append(file[:-5])
    sessions_list.sort(reverse=True)
    return sessions_list

#生成会话标识
def generate_session_name():
    return datetime.datetime.now().strftime("%Y%m%d%H%M%S")


#保存会话信息函数
def save_session():
    if st.session_state.current_session:
        # 构建新的会话对象
        session_data = {
            "nick_name": st.session_state.nick_name,
            "nature": st.session_state.nature,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }
        # 如果sessions目录不存在，则创建
        if not os.path.exists("sessions"):
            os.mkdir("sessions")
        # 保存
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

#加载指定的会话数据
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.messages = session_data["messages"]
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.nature = session_data["nature"]
                st.session_state.current_session = session_name
    except Exception:
        st.error("会话加载失败")
#删除会话
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
            #如果删除的是当前会话，则更新当前会话标识
            if session_name == st.session_state.current_session:
                st.session_state.messages=[]
                st.session_state.current_session = generate_session_name()
            st.success("会话删除成功")
    except Exception:
        st.error("会话删除失败")

#大标题
st.title("ai智伴侣")
#logo

#提示词
system_prompt = """
%s,现在是用户的真实伴侣,请完全代入伴侣角色。

规则:

1. 每次只回1条消息

2. 禁止任何场景或状态描述性文字

3. 匹配用户的语言
4. 回复简短,像微信聊天一样

5. 有需要的话可以用♥*等emoji表情

6. 用符合伴侣性格的方式对话

7. 回复的内容,要充分体现伴侣的性格特征

伴侣性格:

- %s

你必须严格遵守上述规则来回复用户。
"""
#初始化聊天信息
if 'messages' not in st.session_state:
    st.session_state.messages = []
#昵称
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "小甜甜"
#性格
if "nature" not in st.session_state:
    st.session_state.nature = "活泼开朗的东北姑娘"

#会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()

#展示聊天信息
st.text(f"会话名称{st.session_state.current_session}")
for message in st.session_state.messages:
    if message["role"] == "user":
        st.chat_message("user").write(message["content"])
    else:
        st.chat_message("assistant").write(message["content"])
#与大模型交互的客户端
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com")

#左侧侧边栏
with st.sidebar:
    #会话信息
    st.subheader("AI控制面板")
    #新建会话
    if st.button("新建会话",width="stretch",icon="✏️"):
        #保存当前会话
        save_session()
        #创建新的
        if st.session_state.messages:
            st.session_state.messages=[]
            st.session_state.current_session = generate_session_name()
            save_session()
            st.rerun()
    #会话历史
    st.text("历史会话")
    session_list = load_sessions()
    for session in session_list:
        col1,col2=st.columns([5,1])
        with col1:
            if st.button(session,width="stretch",key=f"load_{session}", icon="📄",type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)
                st.rerun()
        with col2:
            if st.button("",width="stretch",key=f"delete_{session}", icon="❌️"):
                delete_session(session)
                st.rerun()
    #分割线
    st.divider()


    st.subheader("伴侣信息")

    nick_name = st.text_input("昵称", placeholder="请输入昵称", value=st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name = nick_name

    nature = st.text_input("性格", placeholder="请输入性格", value=st.session_state.nature)
    if nature:
        st.session_state.nature = nature

#消息输入框
prompt=st.chat_input("请输入你的问题")
if prompt:
    st.chat_message("user").write(prompt)
    print("------>调用ai大模型，提示词:", prompt)
    #保寸用户提示词
    st.session_state.messages.append({"role": "user", "content": prompt})

    #调用大模型
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt % (st.session_state.nick_name,st.session_state.nature)},
            *st.session_state.messages
        ],
        stream=True
    )
    #not flow
    #print("<--------大模型返回的结果：", response.choices[0].message.content)
    #st.chat_message("assistant").write(response.choices[0].message.content)
    #flow
    response_message=st.empty()
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content=chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)

    # 保持大模型返回的结果
    st.session_state.messages.append({"role": "assistant", "content": full_response})
    #保存会话
    save_session()