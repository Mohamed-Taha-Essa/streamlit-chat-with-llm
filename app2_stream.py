import streamlit as st
import os
from langchain_huggingface import HuggingFaceEndpoint ,ChatHuggingFace
from langchain_core.prompts import ChatPromptTemplate,MessagesPlaceholder
from langchain_community.chat_message_histories import StreamlitChatMessageHistory
from langchain_core.runnables import RunnableWithMessageHistory

st.title("AI ChatBot")

with st.sidebar:
    st.title('setting')

    #define setting 
    system_prompt = st.text_area('system_prompt', value="You are a helpful assistant.")
    temperature = st.slider('temperature', min_value=0.0, max_value=1.0, value=0.7)
    max_tokens = st.slider('max_tokens', min_value=100, max_value=10000, value=100)

#initialize the chat model
hugging_face_api_key = os.getenv('hugging_face_api_key')

llm = HuggingFaceEndpoint(
    repo_id="EssentialAI/rnj-1-instruct",
    task="text-generation",
    provider="auto",  # set your provider here
    huggingfacehub_api_token=hugging_face_api_key,
)

# initialize chat model
chat_model = ChatHuggingFace(llm=llm)

#create prompt 
prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    MessagesPlaceholder(variable_name="message_history"),
    ("human", "{input}")
])
#create chain 
chain = prompt | chat_model


#create memory
msgs = StreamlitChatMessageHistory(key = 'chat_history')

#show message if no history 
if len(msgs.messages) == 0:
    msgs.add_ai_message("Hello! How can I help you today?")


#create chain in memory runnable
chain_with_history = RunnableWithMessageHistory(
    chain,
    lambda session_id: msgs,
    input_messages_key="input",
    history_messages_key="message_history",
)


#chat UI
for msg in msgs.messages:
    st.chat_message(msg.type).write(msg.content)

if user_input := st.chat_input("type your message here..."):
    st.chat_message("human").write(user_input)
    response_plachoder = st.empty()
    full_text = ''

    for token in chain_with_history.stream(
            {"input": user_input},
            config={"configurable": {"session_id": "any"}}
        ):
        full_text += token.content
        response_plachoder.markdown(full_text)
    
    

