import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import json
import os

st.set_page_config(page_title="Localizador de Portão - Aeroporto", layout="centered")

st.title("✈️ Mapa de Rota do Terminal Realista")
st.write("Acompanhe o caminho exato do Totem de informações até o seu portão de embarque.")

# Caminhos relativos locais do seu projeto
GATES_ARQ = "dados_gates.json"
consulta_arq = "active_query.json"
totem_posicao = (15, 3)

# Cores de paleta profissional (estilo Blueprint moderno)
cor_fundo = "#1a2530"
cor_paredes = "#2c3e50"
cor_interno = "#34495e"
cor_pista = "#111822"
cor_texto = "#000000"
cor_seguranca = "#e74c3c"

# Carrega os dados reais dos portões que foram gerados pela simulação
if os.path.exists(GATES_ARQ):
    with open(GATES_ARQ, "r", encoding='utf-8') as f:
        gates_dict = json.load(f)
else:
    gates_dict = {"G1": "A, B", "G2": "A, B, C", "G3": "C, D, E", "G4": "A, B, C, D, E"}

lista_nomes_gates = sorted(list(gates_dict.keys()))

# Configuração dinâmica das posições físicas dos portões de forma organizada no mapa real
gates_coordenadas = {}
for i, g_nome in enumerate(lista_nomes_gates):
    if i < len(lista_nomes_gates) / 2:
        # Portões no corredor superior (Norte)
        gates_coordenadas[g_nome] = (4 + i * 2.2, 14)
    else:
        # Portões no corredor inferior (Sul)
        if (i-len(lista_nomes_gates) // 2) < 4:
            gates_coordenadas[g_nome] = (4 + (i - len(lista_nomes_gates) // 2) * 2.2, 11)
        elif (i-len(lista_nomes_gates) //2) >= 4:
            gates_coordenadas[g_nome] = (8 + ((i - len(lista_nomes_gates) // 2) +1) * 2.2, 11)


if os.path.exists(consulta_arq):
    with open(consulta_arq, "r", encoding='utf-8') as f:
        dados_consulta = json.load(f)

    codigo_voo = dados_consulta.get("voo")
    gate_nome = dados_consulta.get("gate")

    if codigo_voo and gate_nome:
        st.success(f"Exibindo rota ativa para o Voo **{codigo_voo}** no **{gate_nome}**")

        # Desenho do mapa 2D realista
        fig, ax = plt.subplots(figsize=(20, 8), dpi=100)
        ax.set_facecolor(cor_pista)
        ax.set_xlim(0, 50)
        ax.set_ylim(0, 20)

        # 1. Estrutura do Lobby de Entrada
        lobby = patches.Rectangle((8, 1), 20, 4, linewidth=2, edgecolor=cor_paredes, facecolor=cor_interno, zorder=2)
        ax.add_patch(lobby)
        ax.text(15, 2.5, "LOBBY PRINCIPAL / CHECK-IN", color=cor_texto, fontsize=9, fontweight='bold', ha='center', va='center', zorder=3)

        # Raio-X / Controle de Segurança
        seguranca = patches.Rectangle((11, 4.2), 8, 0.8, linewidth=1, edgecolor=cor_seguranca, facecolor="#c0392b", alpha=0.5, zorder=2)
        ax.add_patch(seguranca)
        ax.text(15, 4.6, "CONTROLE DE SEGURANÇA (RAIO-X)", color=cor_texto, fontsize=8, fontweight='bold', ha='center', va='center', zorder=3)

        # 2. Corredor Central (Concourse)
        corredor_central = patches.Rectangle((13, 5), 4, 6, linewidth=2, edgecolor=cor_paredes, facecolor=cor_interno, zorder=2)
        ax.add_patch(corredor_central)
        ax.text(15, 8, "DUTY FREE", color=cor_texto, fontsize=8, style='italic', ha='center', va='center', zorder=3)

        # 3. Concurso de Embarque (Lado Principal)
        concurso_norte = patches.Rectangle((3, 11), 40, 3, linewidth=2, edgecolor=cor_paredes, facecolor=cor_interno, zorder=2)
        ax.add_patch(concurso_norte)
        ax.text(15, 12.5, "CONCURSO DE EMBARQUE", color=cor_texto, fontsize=10, fontweight='bold', ha='center', va='center', zorder=3)

        # 4. Portões de Embarque (Físicos)
        for gate, pos in gates_coordenadas.items():
            direcao = 1 if pos[1] == 14 else -1
            # Corpo do portão/jetbridge
            gate_box = patches.Rectangle((pos[0]-0.8, pos[1]), 1.6, 0.8 * direcao, color="#f39c12", alpha=0.6, zorder=3)
            ax.add_patch(gate_box)

            # Círculo indicador do portão
            circulo_cor = "#ff2222" if gate == gate_nome else "#27ae60"
            ax.plot(pos[0], pos[1] + (0.8 * direcao), 'o', color=circulo_cor, markersize=8, zorder=4)
            ax.text(pos[0], pos[1] + (1.2 * direcao), gate, color=cor_texto, fontsize=8, fontweight='bold', ha='center', va='center')

        # 5. Totem
        ax.plot(totem_posicao[0], totem_posicao[1], marker='o', color='#3498db', markersize=12, markeredgecolor='white', markeredgewidth=2, zorder=5)
        ax.text(totem_posicao[0], totem_posicao[1] - 0.6, "VOCÊ ESTÁ AQUI", color='#3498db', fontsize=8, fontweight='bold', ha='center', va='top', zorder=5)

        # 6. Traçado de Rota Dinâmica
        if gate_nome in gates_coordenadas:
            g_pos = gates_coordenadas[gate_nome]
            # Caminho inteligente: Totem -> Segurança -> Corredor Central -> Corredor Embarque -> Portão
            caminho_x = [totem_posicao[0], 15, 15, 15, g_pos[0], g_pos[0]]
            caminho_y = [totem_posicao[1], totem_posicao[1], 4.6, 12.5, 12.5, g_pos[1]]

            ax.plot(caminho_x, caminho_y, color="#00ffcc", linestyle="-", linewidth=3, zorder=4)

            # Adiciona pequenas setas indicadoras de direção
            for i in range(len(caminho_x)-1):
                dx = (caminho_x[i+1] - caminho_x[i]) * 0.5
                dy = (caminho_y[i+1] - caminho_y[i]) * 0.5
                ax.annotate("", xy=(caminho_x[i]+dx, caminho_y[i]+dy), xytext=(caminho_x[i], caminho_y[i]),
                            arrowprops=dict(arrowstyle="->", color="#00ffcc", lw=1.5), zorder=4)

        plt.axis('off')
        plt.tight_layout()
        st.pyplot(fig)
    else:
        st.info("Aguardando uma consulta de voo válida no terminal para traçar a rota...")
else:
    st.info("Aguardando o início da simulação e novas consultas...")