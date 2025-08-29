from mip import *
import numpy as np
from collections import Counter

class Formulacao:

    def __init__(self, data, aux_data) -> None:
        self.data = data
        self.aux_data = aux_data

        self.T = range(len(data.turmas))
        self.S = range(len(data.salas))
        self.P = data.professores_index

        self.Tp = data.id_turmas_professores
        self.R = range(len(aux_data.padroes))
        self.Ri = [[padrao.id for padrao in turma.padrao] for turma in data.turmas]
        self.Ch = aux_data.choque
        self.Tsem = data.turmas_cursos_periodos

        self.b = aux_data.pesos
        self.n = [turma.discentes for turma in data.turmas]
        self.Q = [sala.capacidade for sala in data.salas]

        self.Sl = self.data.tipos_sala
        self.Tl = self.data.tipos_turma
        self.p = [5, 10]
        self.D = [0, 1, 2, 3, 4]
        self.turnos = [0, 1]
        self.turnos_id = {'M': 0, 'T': 1}

        self.solution = []
        # self.salas = []

        self.create_model()
        # self.save_model()

    def save_model(self):
        self.model.write('Dados/Modelo.lp')

    def save_solution(self):
        with open('Dados/Solução.txt', 'w') as f:
            for var in self.solution:
                f.write(f"{var}\n")

    def save_written_solution(self):
        with open('Dados/Solução_Escrita.txt', 'w') as f:
            for var in self.solution:
                var = var.split('_')
                var.pop(0)
                var = [int(el) for el in var]
                
                resposta = f"Nome: {self.data.turmas[var[0]].nome}\nProfessor: {self.data.turmas[var[0]].professor}\nTurma: {self.data.turmas[var[0]].turma}\nSala: {self.data.salas[var[1]].nome}\nPadrão: {self.aux_data.padroes[var[2]].horario}\n\n"

                f.write(resposta)

    def save(self):
        print("Status = ", self.status)
        print(f"Solution value  = {self.model.objective_value:.2f}\n")

        print("Solution:")
        for v in self.model.vars:
            if v.x > 0.00001:
                print(f"{v.name} = {v.x:.2f}")
                if v.name.startswith('x'):
                    self.solution.append(v.name)

    def solve_model(self):

        # status = self.model.optimize(max_seconds=20)
        self.model.verbose = True
        self.status = self.model.optimize(max_seconds=1000)
        # if status != OptimizationStatus.OPTIMAL:
        #     return

        # print("Status = ", self.status)
        # print(f"Solution value  = {self.model.objective_value:.2f}\n")

        # print("Solution:")
        # for v in self.model.vars:
        #     if v.x > 0.00001:
        #         print(f"{v.name} = {v.x:.2f}")
        #         if v.name.startswith('x'):
        #             self.solution.append(v.name)

        # self.save_solution()
        # self.save_written_solution()

    def create_model(self):
        self.model = Model(sense=MAXIMIZE, solver_name=HIGHS)

        x = [[[self.model.add_var(var_type=BINARY,
                                  name=f'x_{i}_{j}_{k}')
                                  for k in (self.R)]
                                  for j in (self.S)]
                                  for i in (self.T)]
        
        # y = [
        #     [self.model.add_var(var_type=BINARY,name=f'y_{p}_{d}')
        #     for d in self.D]
        # for p in self.P.values()]

        # prof_dias = [self.model.add_var(var_type=INTEGER, name=f'prof_dias_{p}') for p in self.P.values()]

        y = [[self.model.add_var(var_type=BINARY, name=f'y_{p}_{t}') for t in self.turnos] for p in self.P.values()]

        # prof_turno_dia


        # Acho que é necessário aumentar a punição de escolher sala normal para turmas que precisam de laboratório 
        # self.model.objective = - xsum(100 * x[i][j][k] for i in self.T for j in self.S for k in self.Ri[i] if self.data.turmas[i].sala == 'Lab' and self.data.salas[j].tipo == 'Sala') 
        # self.model.objective += - xsum(5 * x[i][j][k] for i in self.T for j in self.S for k in self.Ri[i] if self.data.turmas[i].sala == 'Normal' and self.data.salas[j].tipo == 'Laboratório') 
        # self.model.objective += xsum(self.b[k] * x[i][j][k] for i in (self.T) for j in self.S for k in self.Ri[i]) 
        # self.model.objective += - xsum((1 - (self.n[i]/self.Q[j])) * x[i][j][k] for i in self.T for j in self.S for k in self.Ri[i])
        # self.model.objective = xsum(100 * x[i][j][k] for i in self.T for j in self.S for k in self.Ri[i] if self.data.turmas[i].turno_prioritario == self.aux_data.padroes[k].turno)
        # self.model.objective = - xsum(prof_dias[p] for p in self.P.values())


        # self.model.objective = xsum(x[i][j][k] for i in self.T for j in self.S for k in self.Ri[i] if self.aux_data.padroes[k].is_sexta())
        # self.model.objective += - xsum(self.p[m] * x[i][j][k] for m in range(len(self.Sl)) for i in self.Tl[m] for j in list(set(self.S) - set(self.Sl[m])) for k in self.Ri[i])

        for i in (self.T):
                    self.model += xsum(x[i][j][k] for j in self.S for k in self.Ri[i]) == 1, f'alocacao({i})'

        for i in (self.T):
            for j in (self.S):
                self.model += xsum(self.n[i] * x[i][j][k] for k in self.Ri[i]) <= self.Q[j], f'capacidade({i,j})'

        for p in self.Tp.values():
            for H in self.Ch:
                if len(p) > 1:
                    self.model += xsum(x[i][j][k] for i in p for k in H for j in self.S) <= 1

        # # Adaptação da restrição de choque de sala       
        for j in self.S:
            for H in self.Ch:
                self.model += xsum(x[i][j][k] for i in self.T for k in H) <= self.data.salas[j].quantidade

        # # Nova restrição de choque de semestres e cursos
        for curso in self.Tsem.values():
            for sem in curso.values():
                if len(sem) > 1:
                    lista_turmas = [self.data.turmas[i] for i in sem]
                    dictionary = {turma.nome: turma for turma in lista_turmas}
                    sem2 = [turma.index for turma in dictionary.values()]
                    
                    for H in self.Ch:
                        self.model += xsum(x[i][j][k] for i in sem2 for k in H for j in self.S) <= 1

        # i = 0
        # for nome, p in self.P.items():
        #     self.model += xsum(y[p][d] for d in self.D) <= prof_dias[p], f'professor({nome.split()[0]} - {i})'
        #     i += 1

        # count = 0
        # for d in self.D:
        #     for k in self.aux_data.padroes_dias[d]:
        #         for professor, turma in self.Tp.items():
        #             p = self.data.professores_index[professor]
        #             for i in turma:
        #                 if k in self.Ri[i]:
        #                     for j in self.S:
        #                         self.model += x[i][j][k] <= y[p][d], f'relacao - {d} - {p} - {k} - {i} ({count})'
        #                         count += 1


