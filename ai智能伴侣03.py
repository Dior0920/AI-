from platform import system_alias

import streamlit as st
import os
from openai import OpenAI
print("----->重新执行此文件，渲染展示页面")
st.set_page_config(
    page_title="ai智伴侣",
    page_icon="🤖",
    #网页布局
    layout="wide",

    initial_sidebar_state="expanded",
    menu_items={}
)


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
st.session_state.nick_name = "小甜甜"
#性格
st.session_state.nature = "活泼开朗的东北姑娘"

#展示聊天信息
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
    st.subheader("伴侣信息")
    nick_name=st.text_input("昵称",placeholder="请输入昵称",value=st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name = nick_name

    nature=st.text_input("性格",placeholder="请输入性格",value=st.session_state.nature)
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