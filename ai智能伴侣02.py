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
system_prompt = "你是一个小助理，可以回答我的任何问题"

#初始化聊天信息
if 'messages' not in st.session_state:
    st.session_state.messages = []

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
            {"role": "system", "content": system_prompt},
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
