import streamlit as st
import json, os, random
from datetime import date
import plotly.graph_objects as go

# -------------------------
ARQUIVO = "dados_rpg.json"
XP_PARA_NIVEL = 50
ENERGIA_MAX = 100

TIPO_HABITO_XP = {
    "Pequeno": 5,
    "Médio": 10,
    "Importante": 20
}

# -------------------------
def calcular_nivel(xp):
    return xp // XP_PARA_NIVEL + 1

def carregar():
    if os.path.exists(ARQUIVO):
        try:
            with open(ARQUIVO,"r") as f:
                dados = json.load(f)
        except:
            dados = {}
    else:
        dados = {}

    # garantir estrutura
    for chave, padrao in [
        ("xp",0),("nivel",1),("streak",0),
        ("energia",100),("ultimo_dia",""),
        ("habitos",[]),("conquistas",[])
    ]:
        if chave not in dados:
            dados[chave] = padrao

    return dados

def salvar(dados):
    with open(ARQUIVO,"w") as f:
        json.dump(dados,f,indent=4)

# -------------------------
dados = carregar()
st.set_page_config(layout="wide", page_title="RPG Vida")

# -------------------------
# RESET DIÁRIO
hoje = str(date.today())

if dados["ultimo_dia"] != hoje:
    for h in dados["habitos"]:
        h["feito"] = False

    # só aumenta streak se tinha atividade antes
    if dados["ultimo_dia"] != "":
        dados["streak"] += 1

    dados["energia"] = ENERGIA_MAX
    dados["ultimo_dia"] = hoje
    salvar(dados)

# -------------------------
# AVATAR DINÂMICO
def avatar():
    if dados["streak"] < 3:
        return "😴"
    elif dados["streak"] < 7:
        return "💪"
    else:
        return "🔥"

# -------------------------
st.title(f"{avatar()} Evolução RPG")

st.subheader(f"""
Nível: {dados['nivel']}
XP: {dados['xp']}
🔥 Streak: {dados['streak']} dias
⚡ Energia: {dados['energia']}
""")

# -------------------------
# BARRA XP
xp_atual = dados["xp"] % XP_PARA_NIVEL
fig = go.Figure(go.Indicator(
    mode="gauge+number",
    value=xp_atual,
    gauge={'axis':{'range':[0,XP_PARA_NIVEL]},
           'bar':{'color':'gold'}}
))
st.plotly_chart(fig, use_container_width=True)

# -------------------------
# MISSÃO DO DIA
st.write("## 🎯 Missão do Dia")

if dados["habitos"]:
    meta = min(3, len(dados["habitos"]))
    feitos = sum(1 for h in dados["habitos"] if h["feito"])
    st.info(f"Complete {meta} hábitos hoje ({feitos}/{meta})")

# -------------------------
# ADICIONAR HÁBITO
st.write("## ➕ Novo Hábito")

nome = st.text_input("Nome do hábito")
tipo = st.selectbox("Tipo", ["Pequeno","Médio","Importante"])

if st.button("Adicionar hábito"):
    if nome.strip():
        dados["habitos"].append({
            "nome": nome,
            "tipo": tipo,
            "feito": False,
            "xp": 0
        })
        salvar(dados)
        st.rerun()
    else:
        st.warning("Digite um nome válido")

# -------------------------
# LISTA DE HÁBITOS
st.write("## 📜 Seus Hábitos")

for i,h in enumerate(dados["habitos"]):

    st.markdown(f"""
    <div style="
        padding:10px;
        border-radius:10px;
        background:{'#d4edda' if h['feito'] else '#f8d7da'};
        margin-bottom:8px;
    ">
    {h['nome']} ({h['tipo']}) {'✅' if h['feito'] else '❌'}
    </div>
    """, unsafe_allow_html=True)

    col1,col2,col3 = st.columns([2,2,1])

    # COMPLETAR
    if col1.button("Feito", key=f"f{i}"):
        if not h["feito"] and dados["energia"] >= 10:
            ganho = TIPO_HABITO_XP[h["tipo"]]

            h["feito"] = True
            h["xp"] = ganho

            dados["xp"] += ganho
            dados["energia"] -= 10

            novo = calcular_nivel(dados["xp"])
            if novo > dados["nivel"]:
                dados["nivel"] = novo
                st.balloons()
                st.success("🔥 LEVEL UP!")

            salvar(dados)
            st.rerun()

    # DESFAZER
    if col2.button("Desfazer", key=f"d{i}"):
        if h["feito"]:
            dados["xp"] -= h.get("xp", 0)
            dados["xp"] = max(dados["xp"], 0)

            h["feito"] = False
            h["xp"] = 0

            salvar(dados)
            st.rerun()

    # REMOVER
    if col3.button("🗑", key=f"r{i}"):
        dados["habitos"].pop(i)
        salvar(dados)
        st.rerun()

# -------------------------
# DICAS INTELIGENTES
st.write("## 🤖 Dicas")

if st.button("Gerar dica"):
    if dados["streak"] < 3:
        st.warning("Comece pequeno. Consistência > intensidade.")
    elif dados["streak"] < 7:
        st.info("Você está evoluindo. Aumente o desafio.")
    else:
        st.success("Modo lendário. Continue assim!")

# -------------------------
# CONQUISTAS
if dados["xp"] >= 100 and "💎 100 XP" not in dados["conquistas"]:
    dados["conquistas"].append("💎 100 XP")
    st.success("🏆 Nova conquista!")
    salvar(dados)

if dados["conquistas"]:
    st.write("## 🏅 Conquistas")
    for c in dados["conquistas"]:
        st.write(c)
