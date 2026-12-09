# importação de bibliotecas importantes para o programa funcionar:

from pprint import pprint
import json
import random
from datetime import datetime, timedelta
import time
import threading
import os

caminho = ""

# Função que executa a extração dos dados com bloco with e permite
# guardá-los em uma variável. Caso o usuário passe o caminho incorreto, ela
# pede um novo arquivo.

def le_linhas(caminho) -> list:
    """
    Função que tenta ler o conteúdo do arquivo informado. Caso não seja encontrado,
    a função informa isso ao usuário e pede uma nova entrada.

    Args:
      caminho (str): informa onde está o arquivo.
    Returns:
      list: conteúdo do arquivo. Cada elemento da lista é uma linha em formato de string.
    """
    while True:
        try:
            with open(caminho, 'r', encoding='utf-8') as dados:
                linhas = dados.readlines()
                return linhas
        except FileNotFoundError:
            print("Arquivo não encontrado, favor informar outro caminho.")
            caminho = str(input("Digite o caminho do arquivo local: "))

# Com a extração das linhas feita pela função acima, é feito o
# processamento das linhas e formação de strings na função abaixo.

def processa_linhas(linhas) -> tuple[str, str]:
    """
    Função que recebe as linhas e as transforma em duas strings separadas.

    Args:
        linhas (list): informa qual lista deve ser processada.
    Returns:
        tuple: Uma tupla contendo duas strings:
            - mapeamento_gates (str): String com a estrutura de definição dos gates.
            - flights_raw (str): String com os dados brutos dos voos.
    """
    gates = []
    voos = []
    item = 0
    while item < len(linhas):
        if linhas[item].startswith('"""'):
            gates = linhas[0:item]
        if linhas[item].startswith("flights_raw"):
            voos = linhas[item:-1]
            break
        item += 1
    mapeamento_gates = ""
    flights_raw = ""
    for gate in gates:
        mapeamento_gates += gate
    mapeamento_gates += '"""'
    for voo in voos:
        flights_raw += voo
    flights_raw += '"""'
    return mapeamento_gates, flights_raw

# As duas funções a seguir farão o tratamento de cada uma das strings criadas
# acima, e cada uma retornará um dicionário. A função tratamento_gates
# tratará a string mapeamento_gates, enquanto a tratamento_voos, a flights_raw.

def tratamento_gates(dado_bruto) -> dict:
    """
        Função que trata os dados dos gates e transforma-os em um dicionário estruturado.

        Args:
            dado_bruto (str): É a string com as informações dos gates.
        Returns:
            dict: É o dicionário com cada gate. Cada item é um par, no qual o número do gate é a chave
                  e a string de tamanhos compatíveis é o valor.
    """
    gates = []
    tamanhos = []
    separacao1 = dado_bruto.split("\n")[1:-1]
    separacao2 = []
    for par in separacao1:
        separacao2.append(par.split(":"))
    for lista in separacao2:
        gates.append(lista[0])
        tamanhos.append(lista[1].lstrip())
    dicionario_gates = {}
    i = 0
    while i < len(gates):
        dicionario_gates[gates[i]] = tamanhos[i]
        i += 1
    return dicionario_gates

def tratamento_voos(timetable) -> dict:
    """
       Função que trata os dados da tabela de horários e os transforma em um dicionário estruturado.
       Args:
           timetable (str): É a string com as informações dos voos.
       Returns:
           dict: É o dicionário com cada voo. Cada item é um par, no qual o número do voo é a chave
                 e o valor é um dicionário aninhado. Neste dicionário, há as chaves 'chegada', 'saída' e 'tamanho' com seus
                 respectivos valores.
    """
    separacao_voos = timetable.split("\n")[1:-1]
    dados_estruturados = {}
    for voo in separacao_voos:
        n_voo = voo.split(":", 1)[0]
        i_voo = voo.split(":", 1)[1]
        info_voos = {}
        info_voos["chegada"] = i_voo.split(",")[0].strip()
        info_voos["saída"] = i_voo.split(",")[1]
        info_voos["tamanho"] = i_voo.split(",")[2]
        dados_estruturados[n_voo] = info_voos
    return dados_estruturados

# Caminhos locais para salvar os dados processados

gates_arq = "dados_gates.json"
voos_arq = "dados_voos.json"

# Salvamento dos dados processados em dois arquivos separados localmente:

def salva_arquivo(gates, tabela, local1, local2) -> None:
    """
      Função que salva os dicionários com os dados em arquivos de texto separados.
      Args:
          gates (dict): É o dicionário de gates que será salvo em local1.
          tabela (dict): É o dicionário de voos que será salvo em local2.
          local1 (str): Caminho em que o arquivo deve ser salvo.
          local2 (str): Idem.
    """
    with open(local1, "w", encoding='utf-8') as arquivo:
        json.dump(gates, arquivo, ensure_ascii=False, indent=4)
        print(f"Arquivo salvo com sucesso em {local1}.")
    with open(local2, "w", encoding='utf-8') as arquivo:
        json.dump(tabela, arquivo, ensure_ascii=False, indent=4)
        print(f"Arquivo salvo com sucesso em {local2}.")

# Execução do processamento como um todo:

def processa_dados() -> None:
    """
        Esta função executa as funções definidas acima, e organiza todo o funcionamento da parte de processamento dos dados.
    """
    linhas = le_linhas(caminho)
    mapeamento_gates, flights_raw = processa_linhas(linhas)
    gates = tratamento_gates(mapeamento_gates)
    tabela = tratamento_voos(flights_raw)
    salva_arquivo(gates, tabela, gates_arq, voos_arq)
    print(f"O processamento dos dados foi concluído. Verifique os arquivos salvos em {gates_arq, voos_arq}")

# Por fim, a função que acabou de ser definida é chamada, e o processamento
# dos dados e o salvamento deles em dois arquivos localmente são executados.

processa_dados()

# Simulação do funcionamento do aeroporto:

# Inicialmente, precisa-se recuperar os dados que foram processados
# anteriormente. Para isso, foi definida a função a seguir:

def recuperar_dados(arquivo) -> dict:
    """
      Função que tenta recuperar os dicionários salvos anteriormente e os salvar em variáveis.
      Args:
          arquivo (str): caminho do arquivo que deve ser lido.
      Returns:
          dict: É o tipo de dado que está dentro do arquivo. Como foram salvos dicts, o tipo é dict.
    """
    while True:
        try:
            with open(arquivo, "r", encoding='utf-8') as dados:
                linhas = json.load(dados)
                return linhas
        except FileNotFoundError:
            print("Arquivo não encontrado, por favor, informe outro caminho.")
            arquivo = str(input("Digite outro caminho:"))

# Abaixo, executamos a função que acabou de ser definida, e salvamos os
# dicionários em duas variáveis.

gates_dict = recuperar_dados(gates_arq)
timetable_dict = recuperar_dados(voos_arq)

# O dicionário timetable_dict possui horários de chegada e sáida para cada
# voo no formato de strings, mas eles precisam do formato datetime. Para fazer a
# conversão, foi definida a função abaixo:

def conversao(dicionario) -> dict:
    """
      Função que corrige os horários de chegada e saída de cada voo para o formato datetime no dicionário timetable_dict.
      Também corrige a string da chave tamanho.
      Args:
          dicionario (dict): dicionário em que deve ser feita a correção.
      Returns:
          dict: Novo dicionário já com correções.
    """
    for voo, info in dicionario.items():
        info["chegada"] = datetime.strptime(info["chegada"], "%H:%M")
        info["saída"] = datetime.strptime(info["saída"], "%H:%M")
        info["tamanho"] = info["tamanho"].strip()
    return dicionario

# Chamada da função acima para correção do formato dos horários:

timetable_dict = conversao(timetable_dict)

# Adaptação do código para POO:
# Definição das classes Gate, Voo e Tempo:

class Gate:
    """
      Essa classe representa os locais para onde os voos são direcionados após pousarem.

      Attributes:
          numero_gate (str): É a identificação do gate.
          tamanho (str): são os tamanhos de aeronaves compatíveis com o respectivo gate. Foi adotado o padrão de letras
              de A até E, sendo A a menor até E, que é a maior classe. Além disso, estas letras estão separadas por vírgulas.
          usado_por (NoneType or str): Informa  o número do voo que está ocupando o gate. Por padrão, ele recebe o valor None,
                indicando que o gate está vazio.
    """
    # Declaração dos atributos:
    def __init__(self, numero_gate, tamanho):
        """
            Inicializa os atributos de instância da classe gate.
            Args:
                numero_gate (str): é a string com o número/nome do gate.
                tamanho (str): é a string com os tamanhos compatíveis.
        """

        self.numero_gate = numero_gate
        self.tamanho = tamanho
        self.usado_por = None

class Voo:
    """
      Cada objeto instanciado a partir dessa classe é um voo.

      Attributes:
          numero_voo (str): É o identificador do voo, que possui formato 'FL...'.
          chegada (datetime): É o horário de pouso do voo. Usado para fazer as comparações mais abaixo no programa.
          saída (datetime): É o horário de decolagem do voo. Usado para fazer as comparações mais abaixo no programa.
          tamanho (str): É o tamanho da aeronave que está realizando o voo. Neste caso, há uma string com uma letra
              (qualquer uma entre A e E).
      """
    voo_gate = {} #Este dicionário representa o estado do aeroporto em cada instante de tempo do programa.

    # Declaração dos atributos:
    def __init__(self, numero_voo, chegada, saída, tamanho):
        """
            Declaração dos atributos de instância da classe voos.
            Args:
                numero_voo (str): identificador do voo.
                chegada (datetime): horário de chegada do voo.
                saída (datetime): horário de saída do voo.
                tamanho (str): tamanho da aeronave.
        """
        self.numero_voo = numero_voo
        self.chegada = chegada
        self.saída = saída
        self.tamanho = tamanho
        self.gate_atribuido = None

    # Declaração dos métodos:
    def atribuir(self, lista_gates):
        """
            Este método de instância filtra os gates compatíveis com a instância (voo) a partir dos critérios tamanho e disponibilidade.
            Args:
                lista_gates (list): é a lista com os gates do aeroporto. Cada item da lista é um objeto da classe Gate.
        """
        gates_disp = []
        for gate in lista_gates:
            if self.tamanho in gate.tamanho and gate.usado_por is None:
                gates_disp.append(gate)
        if gates_disp:
            gate_chosen = random.choice(gates_disp)
            self.gate_atribuido = gate_chosen
            gate_chosen.usado_por = self
            Voo.voo_gate[self.numero_voo] = gate_chosen.numero_gate

    def desatribuir(self):
        """
            Este método de instância é acionado quando está no horário de partida do voo. Ele atualiza o estado do gate para disponível,
            o do voo para nenhum e apaga o voo do dict voo_gate.
            Args:
                None
        """
        if self.gate_atribuido:
            self.gate_atribuido.usado_por = None
            self.gate_atribuido = None
            if self.numero_voo in Voo.voo_gate.keys():
                del Voo.voo_gate[self.numero_voo]

class Tempo:
    """
      Essa classe representa o tempo no programa.

      Attributes:
          tempo_atual (datetime): Representa o tempo no programa.
    """
    # Declaração dos atributos:
    def __init__(self, inicio_datetime):
        """
             Declaração dos atributos de instância da classe tempo.
             Args:
                 inicio_datetime (datetime): É o horário de início informado ao programa.
        """

        self.tempo_atual = inicio_datetime
    # Declaração dos métodos:
    def avancar_minuto(self, minutos=1):
        """
             Método que avança o tempo em um minuto.
             Args:
                 minutos (int): Indica o incremento que deve ser feito ao tempo_atual no programa.
                     Por padrão, ele é de um minuto para cada atualização.
        """
        self.tempo_atual += timedelta(minutes=minutos)

    def obter_tempo(self) -> datetime:
        """
              Método que informa qual o tempo atual para o programa. Neste caso,
              ele facilita fazer comparações de horário e é usado de forma interna pelo programa.

              Returns:
                  datetime: É o horário que está no programa no momento em que este método é acionado.
        """
        return self.tempo_atual

    def __str__(self) -> str:
        """
              Outro método que permite saber o tempo atual para o programa. Ele facilita
              acessar o horário para informar ao usuário,
              uma vez que basta fazer um print do objeto da classe Tempo.

              Returns:
                  str: retorna o horário ao usuário com o intuito de informá-lo.
        """
        return self.tempo_atual.strftime("%H:%M")

# Instanciação dos objetos das classes Gate e Voo. Eles já serão salvos em listas:

gates_list = []
for num, tam in gates_dict.items():
    gates_list.append(Gate(num, tam))

voos_list = []
for num, info in timetable_dict.items():
    voos_list.append(Voo(num, info["chegada"], info["saída"], info["tamanho"]))

# Inicializa o gerenciador de tempo com o horário do primeiro voo da tabela:

if voos_list:
    primeiro_horario = min(voo.chegada for voo in voos_list)
    relogio = Tempo(primeiro_horario)

# Controle de execução das threads:

simulacao_ativa = True
lock = threading.Lock()

def atualizar_tempo_e_voos() -> None:
    """
    Principal função da simulação. É responsável por avançar o tempo e simular o papel do controlador de voo,
    uma vez que atribui um gate quando o voo pousa e desatribui quando é a hora da partida.
    Args:
        None
    Returns:
        None
    """
    global simulacao_ativa
    while simulacao_ativa:
        with lock:
            tempo_atual = relogio.obter_tempo()
            for voo in voos_list:
                if voo.chegada <= tempo_atual < voo.saída:
                    if not voo.gate_atribuido:
                        voo.atribuir(gates_list)
                elif tempo_atual >= voo.saída:
                    voo.desatribuir()
            relogio.avancar_minuto(1)
        time.sleep(5)

thread_tempo = threading.Thread(target=atualizar_tempo_e_voos, daemon=True)
thread_tempo.start()

# Criação do arquivo de comunicação local para o Streamlit

consulta_arq = "active_query.json"
with open(consulta_arq, "w", encoding='utf-8') as f:
    json.dump({}, f)

print(f"\nSimulação iniciada no horário: {relogio}")

# Laço principal interativo:

while True:
    codigo_voo_input = input(f"Digite o código do voo para consulta (ou 'SAIR'): ").strip().upper()

    if codigo_voo_input == 'SAIR':
        simulacao_ativa = False
        print("Simulação encerrada.")
        break

    with lock:
        tempo_atual = relogio.obter_tempo()
        voo_encontrado = next((voo for voo in voos_list if voo.numero_voo == codigo_voo_input), None)

        if voo_encontrado:
            if tempo_atual < voo_encontrado.chegada:
                print(f"[{relogio}] O voo {codigo_voo_input} ainda não pousou.")
            elif tempo_atual >= voo_encontrado.saída:
                print(f"[{relogio}] O voo {codigo_voo_input} já partiu.")
            else:
                gate_nome = Voo.voo_gate.get(codigo_voo_input)
                if gate_nome:
                    print(f"[{relogio}] O voo {codigo_voo_input} está estacionado no gate {gate_nome}.")

                    # Grava no arquivo local para o Streamlit ler
                    with open(consulta_arq, "w", encoding='utf-8') as f:
                        json.dump({"voo": codigo_voo_input, "gate": gate_nome}, f)

                    print("-> Mapa atualizado! Abra o seu navegador na página do Streamlit para visualizar.")
                else:
                    print(f"[{relogio}] O voo {codigo_voo_input} está aguardando liberação de gate.")
        else:
            print(f"[{relogio}] Voo {codigo_voo_input} não encontrado na lista.")