import pandas as pd
import copy

from turma import Turma
from sala import Sala

class Data:
    def __init__(self):
       self.turmas = []
       self.salas = []
       self.nomes_professores = []
       self.professores_index = dict()
       self.id_turmas_professores = dict()
       self.prioridade_manha = False
    
    def load(self, ano, reduzido):
        self.load_turmas(ano, reduzido)
        self.load_salas()
        
    def load_turmas(self, ano, reduzido):
        dados_turmas = pd.ExcelFile(f'Dados/Dados_CI.xlsx').parse(f'Turmas_{ano}')  

        # dados_turmas['Horários Proibidos'] = dados_turmas['Horários Proibidos'].fillna('')  

        dados_turmas['Professor'] = dados_turmas['Professor'].apply(lambda x: x.split('/')) 

        dados_turmas['Indice'] = dados_turmas.index
        
        for _, row in dados_turmas.iterrows():
            cursos = row['Cursos'].split('/')

            for i in range(len(cursos)):
                curso = cursos[i].split('(')
                curso[0] = curso[0].rstrip()
                curso[1] = int(curso[1].split(')')[0])
                cursos[i] = tuple(curso)

            discentes = row['Discentes'] if int(row['Discentes'] <= 70) else 70
            turma = Turma(row['Codigo'], row['Turma'], row['Nome'], row['Professor'], row['Creditos'], discentes, cursos, row['Sala'], row['Indice'], row['Horario Atual'])
            self.turmas.append(turma)

        professores = dados_turmas['Professor'].tolist()

        professores = [professor for sub_professor in professores for professor in sub_professor]
        
        self.nomes_professores = sorted(list(set(professores)))

        for i in range(len(self.nomes_professores)):
            self.professores_index[self.nomes_professores[i]] = i


        dados_explode = dados_turmas.explode('Professor').drop_duplicates()

        self.id_turmas_professores = dados_explode.groupby('Professor')['Indice'].apply(list).to_dict()

        self.tipos_turma = [[turma.index for turma in self.turmas if turma.sala == 'Normal'], [turma.index for turma in self.turmas if turma.sala == 'Lab']]

    def load_salas(self):
        dados_salas = pd.ExcelFile('Dados/Dados_CI.xlsx').parse('Salas')

        dados_salas['Indice'] = dados_salas.index

        for _, row in dados_salas.iterrows():
            sala = Sala(row['Tipo'], row['Capacidade'], row['Quantidade'], row['Nome'], row['Indice'])
            self.salas.append(sala)

        self.tipos_sala = [[sala.index for sala in self.salas if sala.tipo == 'Sala'], [sala.index for sala in self.salas if sala.tipo == 'Laboratório']]

    def get_info_cursos(self):
        cursos = ['CIÊNCIA DA COMPUTAÇÃO', 'ENGENHARIA DA COMPUTAÇÃO', 'CIÊNCIA DE DADOS E INTELIGÊNCIA ARTIFICIAL']
        periodos = [0,1,2,3,4,5,6,7,8,9,10]
        self.turmas_cursos_periodos = {key: {key_2: [] for key_2 in periodos} for key in cursos}

        for turma in self.turmas:
            for curso, periodo in turma.cursos:
                self.turmas_cursos_periodos[curso][periodo].append(turma.index)

        copia_turmas_cursos = copy.deepcopy(self.turmas_cursos_periodos)

        for curso, dict in copia_turmas_cursos.items():
            for periodo, disciplinas in dict.items():
                if len(disciplinas) == 0:
                    self.turmas_cursos_periodos[curso].pop(periodo)

    def set_prioridade_turno(self):
        if self.prioridade_manha:
            turno = 'M'
            other = 'T'
        else:
            turno = 'T'
            other = 'M'

        for curso in self.turmas_cursos_periodos.values():
            for periodo, turmas in curso.items():
                turno_prioritario = other if periodo % 2 == 0 else turno
                for id_turma in turmas:
                    self.turmas[id_turma].turno_prioritario = turno_prioritario

    def set_prioridade_dias_professores(self):
        self.prioridade_dias_trabalhados_professores = [1 for _ in range(len(self.nomes_professores))]

    def set_id_periodos(self):
        offset = 0
        self.curso_periodo_offset = dict()
        for curso, info in self.turmas_cursos_periodos.items():
            self.curso_periodo_offset[curso] = offset
            offset += len(info.keys())

    def set_prioridade_turno_professores(self):
        if self.prioridade_manha:
            turno = 'M'
            other = 'T'
        else:
            turno = 'T'
            other = 'M'

        self.prioridade_turno_professores = [turno if i%2==0 else other for i in range(len(self.nomes_professores))]

        for turma in self.turmas:
            if len(turma.professor) > 1:
                professores = turma.professor
                turno = self.prioridade_turno_professores[self.professores_index[professores[0]]]

                for professor in professores:
                    t = self.prioridade_turno_professores[self.professores_index[professor]]

                    if t != turno:
                        self.prioridade_turno_professores[self.professores_index[professor]] = turno
