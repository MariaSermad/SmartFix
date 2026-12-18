import os
import streamlit as st
from groq import Groq

def _secret(name,default=None):
    value=os.getenv(name)
    if value: return value
    try: return st.secrets.get(name,default)
    except Exception: return default

def get_client():
    key=_secret("GROQ_API_KEY")
    if not key: raise RuntimeError("GROQ_API_KEY is missing. Add it to .env or Streamlit secrets.")
    return Groq(api_key=key)

def ask_groq(messages,temperature=0.3,max_tokens=900):
    model=_secret("GROQ_MODEL","llama-3.3-70b-versatile")
    response=get_client().chat.completions.create(model=model,messages=messages,temperature=temperature,max_tokens=max_tokens)
    return response.choices[0].message.content
