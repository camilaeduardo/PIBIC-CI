import numpy as np
import copy
from padrao2 import Padrao2

class Turma:
    def __init__(self, codigo, turma, nome, professor, creditos, discentes, cursos, sala, index, horario_atual):
        self.codigo = codigo
        self.turma = turma
        self.nome = nome
        self.professor = professor
        self.creditos = creditos
        self.discentes = discentes
        self.cursos = cursos
        self.sala = sala
        self.index = index
        self.turno_prioritario = None
        self.horario_atual = horario_atual
        self.padrao_atual = None
        # self.horarios_proibidos = Padrao2(horario=horarios_proibidos)

    def remove_horarios_proibidos(self):

        self.horarios_proibidos.break_horario()

        horarios_copia = copy.deepcopy(self.padrao)
        
        for i in range(len(self.padrao)):

            horarios_copia[i].break_horario()

            choque = set(self.horarios_proibidos.horario_quebrado).intersection(horarios_copia[i].horario_quebrado)

            if len(choque) != 0:
                self.padrao.remove(horarios_copia[i])

    def set_padrao(self, padrao):

        self.padrao = padrao

        # for i in range(len(self.padrao)):
        #     if self.padrao[i].horario == self.horario_atual.horario:
        #         self.padrao = [self.padrao[i]]
        #         break

        # if self.horarios_proibidos.horario != '':
        #     self.remove_horarios_proibidos()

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