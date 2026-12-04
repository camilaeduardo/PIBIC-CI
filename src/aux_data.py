import copy
from padrao2 import Padrao2

class auxData():
    def __init__(self, data):
        self.padroes = []
        self.padroes_por_credito = []
        self.choque = []
        self.ids_padroes_creditos = dict()
        self.pesos = []
        self.data = data

    def load(self, ano):
        self.load_padroes_por_credito(ano)
        self.load_padroes()
        self.load_pesos()

    def load_padroes(self):
        self.padroes = [elemento for lista in self.padroes_por_credito for elemento in lista]

    def _get_semestre_anterior(self, ano):
        ano, semestre = ano.split('.')

        if int(semestre) == 2:
            return f'{ano}.1'

        return f'{int(ano)-1}.2'

    def load_padroes_por_credito(self, ano):
        i = 0
        id = 0
        creditos = [2,3,4]
        with open(f'Dados/Padroes_Por_Credito_{self._get_semestre_anterior(ano)}.txt', 'r') as f:
                while True:
                    line = f.readline()
                    
                    if not line:
                        break

                    line = line.rstrip('\n')

                    padroes_pesos = [(elemento.split(' = ')[0], int(elemento.split(' = ')[1])) for elemento in line.split(', ')]

                    padrao_credito = [Padrao2(horario=elemento[0], id=id + index, creditos=creditos[i], peso=elemento[1]) for index, elemento in enumerate(padroes_pesos)]
                    self.padroes_por_credito.append(padrao_credito)

                    id += len(padrao_credito)
                    i += 1   

    def load_pesos(self):
        self.pesos = [padrao.peso for padrao in self.padroes]

    def get_ids_padroes_creditos(self):
        creditos = [2,3,4]

        for i in range(len(self.padroes_por_credito)):
            lista_id = [padrao.id for padrao in self.padroes_por_credito[i]]
            self.ids_padroes_creditos[creditos[i]] = lista_id

    def assign_padroes_turmas(self):

        for i in range(len(self.data.turmas)):
            index = self.data.turmas[i].creditos - 2
            copia_padroes = copy.deepcopy(self.padroes_por_credito[index])

            self.data.turmas[i].set_padrao(copia_padroes)

    def get_horarios(self):
        resposta = []

        dias = [2,3,4,5,6]
        turnos = ['M', 'T', 'N']
        horarios = [1,2,3,4,5,6]

        for dia in dias:
            for turno in turnos:
                if turno == 'N':
                    range1 = len(horarios) - 2
                else:
                    range1 = len(horarios)

                for i in range(range1):
                    hora = [f'{dia}{turno}{horarios[i]}']
                    resposta.append(hora)

        return resposta
    
    def choque_horarios(self):
        horarios = self.get_horarios()

        for horario in horarios:
            choque_horarios = set()

            for i in range(len(self.padroes)):
                self.padroes[i].break_horario()

                choque = set(self.padroes[i].horario_quebrado).intersection(horario)

                if len(choque) != 0:
                    choque_horarios.add(self.padroes[i].id)

            if len(choque_horarios) != 0:
                self.choque.append(choque_horarios)

        copia_choque = copy.deepcopy(self.choque)
        removed = []

        for i in range(len(copia_choque)):
            for j in range(len(copia_choque)):
                if i == j or j in removed:
                    continue
                
                if copia_choque[i].issubset(copia_choque[j]):
                    self.choque.remove(copia_choque[i])
                    removed.append(i)
                    break

        for i in range(len(self.choque)):
            self.choque[i] = list(self.choque[i])

    def set_padroes_dias(self):
        self.padroes_dias = {}

        for padrao in self.padroes:
            for day in padrao.used_days:
                day = int(day) - 2
                if day not in self.padroes_dias:
                    self.padroes_dias[day] = []

                self.padroes_dias[day].append(padrao.id)

    # def set_padrao_atual(self):
    #     padroes_por_codigo = {}

    #     for turma in self.data.turmas:
    #         chave = (turma.codigo, frozenset(turma.cursos))

    #         if chave not in padroes_por_codigo:
    #             padroes_por_codigo[chave] = []

    #         for padrao_id in self.ids_padroes_creditos[turma.creditos]:
    #             if self.padroes[padrao_id].horario == turma.horario_atual:
    #                 if padrao_id not in padroes_por_codigo[chave]:
    #                     padroes_por_codigo[chave].append(padrao_id)

    #     for turma in self.data.turmas:
    #         chave = (turma.codigo, frozenset(turma.cursos))
    #         turma.padrao_atual = padroes_por_codigo[chave].copy()

    def set_padrao_atual(self):
        for turma in self.data.turmas:
            for padrao_id in self.ids_padroes_creditos[turma.creditos]:
                if self.padroes[padrao_id].horario == turma.horario_atual:
                    turma.padrao_atual = self.padroes[padrao_id]
                    