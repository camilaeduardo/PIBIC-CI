from mip import *
import numpy as np
from collections import Counter

class Formulacao:

    def __init__(self, data, aux_data, modelo, ano) -> None:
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
        self.Rd = self.aux_data.padroes_dias
        self.dp = self.data.prioridade_dias_trabalhados_professores

        self.periodos = range(sum([len(info.keys()) for info in data.turmas_cursos_periodos.values()]))
        self.offset = data.curso_periodo_offset

        self.beneficio = 1.5 * max([p.peso for p in aux_data.padroes])

        self.St = [
            [j for j in self.S
            if self.data.salas[j].capacidade >= self.data.turmas[i].discentes]
            for i in self.T
        ]

        self.modelo = modelo
        self.ano = ano

        self.solution = []
        # self.salas = []

        self.create_model()
        # self.save_model()

    def save_model(self):
        self.model.write('Dados/Modelo.lp')

    def save_solution(self):
        with open(f'Dados/Solução_{self.modelo}_{self.ano}.txt', 'w') as f:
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
        # print("Status = ", self.status)
        # print(f"Solution value  = {self.model.objective_value:.2f}\n")

        # print("Solution:")
        for v in self.model.vars:
            if v.x > 0.00001:
                # print(f"{v.name} = {v.x:.2f}")
                if v.name.startswith('x'):
                    self.solution.append(v.name)

    def solve_model(self):

        # status = self.model.optimize(max_seconds=20)
        self.model.verbose = False
        self.status = self.model.optimize(max_seconds=3600)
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

        # x = [[[self.model.add_var(var_type=BINARY,
        #                           name=f'x_{i}_{j}_{k}')
        #                           for k in (self.R)]
        #                           for j in (self.S)]
        #                           for i in (self.T)]
        
        x = {
            i: {
                j: {
                    k: self.model.add_var(
                        var_type=BINARY,
                        name=f'x_{i}_{j}_{k}'
                    )
                    for k in self.R
                }
                for j in self.St[i]
            }
            for i in self.T
        }
        # y = [
        #     [self.model.add_var(var_type=BINARY,name=f'y_{p}_{d}')
        #     for d in self.D]
        # for p in self.P.values()]

        # prof_dias = [self.model.add_var(var_type=INTEGER, name=f'prof_dias_{p}') for p in self.P.values()]

        # z = [
        #     [self.model.add_var(var_type=BINARY,name=f'z_{p}_{d}')
        #     for d in self.D]
        # for p in self.periodos]

        # periodo_dias = [self.model.add_var(var_type=INTEGER, name=f'periodo_dias_{p}') for p in self.periodos]

        

        # y = [[self.model.add_var(var_type=BINARY, name=f'y_{p}_{t}') for t in self.turnos] for p in self.P.values()]

        # prof_turno_dia


        # Acho que é necessário aumentar a punição de escolher sala normal para turmas que precisam de laboratório 
        self.model.objective = - xsum(10 * x[i][j][k] for i in self.T for j in self.St[i] for k in self.Ri[i] if self.data.turmas[i].sala == 'Lab' and self.data.salas[j].tipo == 'Sala') 
        self.model.objective += - xsum(5 * x[i][j][k] for i in self.T for j in self.St[i] for k in self.Ri[i] if self.data.turmas[i].sala == 'Normal' and self.data.salas[j].tipo == 'Laboratório') 
        self.model.objective += xsum(self.b[k] * x[i][j][k] for i in (self.T) for j in self.St[i] for k in self.Ri[i]) 
        self.model.objective += - xsum((1 - (self.n[i]/self.Q[j])) * x[i][j][k] for i in self.T for j in self.St[i] for k in self.Ri[i])

        # # FO para alternar os turnos dos períodos
        # self.model.objective += xsum(self.beneficio * x[i][j][k] for i in self.T for j in self.St[i] for k in self.Ri[i] if self.data.turmas[i].turno_prioritario == self.aux_data.padroes[k].turno)

        # self.model.objective += - xsum(self.beneficio * prof_dias[p] for p in self.P.values())
        # self.model.objective += - xsum(self.beneficio * periodo_dias[p] for p in self.periodos)

        # self.model.objective += xsum(self.beneficio * x[i][j][k] for p_nome, p in self.P.items() for i in self.data.id_turmas_professores[p_nome] for j in self.St[i] for k in self.Ri[i] if self.data.prioridade_turno_professores[p] == self.aux_data.padroes[k].turno)


        # self.model.objective = xsum(x[i][j][k] for i in self.T for j in self.St[i] for k in self.Ri[i] if self.aux_data.padroes[k].is_sexta())
        # self.model.objective += - xsum(self.p[m] * x[i][j][k] for m in range(len(self.Sl)) for i in self.Tl[m] for j in list(set(self.S) - set(self.Sl[m])) for k in self.Ri[i])

        for i in (self.T):
                    self.model += xsum(x[i][j][k] for j in self.St[i] for k in self.Ri[i]) == 1, f'alocacao({i})'

        # for i in (self.T):
        #     for j in (self.S):
        #         self.model += xsum(self.n[i] * x[i][j][k] for k in self.Ri[i] if j in self.St[i]) <= self.Q[j], f'capacidade({i,j})'

        # for p in self.Tp.values():
        #     for H in self.Ch:
        #         if len(p) > 1:
        #             self.model += xsum(x[i][j][k] for i in p for k in H for j in self.St[i]) <= 1

        # Adaptação da restrição de choque de sala       
        # for j in self.S:
        #     for H in self.Ch:
        #         self.model += xsum(x[i][j][k] for i in self.T for k in H if j in self.St[i]) <= self.data.salas[j].quantidade

        # Nova restrição de choque de semestres e cursos
        # for curso in self.Tsem.values():
        #     for sem in curso.values():
        #         if len(sem) > 1:
        #             lista_turmas = [self.data.turmas[i] for i in sem]
        #             dictionary = {turma.nome: turma for turma in lista_turmas}
        #             sem2 = [turma.index for turma in dictionary.values()]
                    
        #             for H in self.Ch:
        #                 self.model += xsum(x[i][j][k] for i in sem2 for k in H for j in self.St[i]) <= 1

        # Restrição para minimizar os dias trabalhados pelos professores
        # for nome, p in self.P.items():
        #     self.model += xsum(y[p][d] for d in self.D) <= 1 + prof_dias[p]

        # for d in self.D:
        #     for k in self.aux_data.padroes_dias[d]:
        #         for professor, turma in self.Tp.items():
        #             p = self.data.professores_index[professor]
    
        #             self.model += xsum(x[i][j][k] for i in turma for j in self.St[i] if k in self.Ri[i]) <= y[p][d]


        # # Restrição para minimizar os dias de aula dos períodos
        # for curso, info in self.Tsem.items():
        #     offset = self.offset[curso] - 1

        #     for p in info.keys():
        #         self.model += xsum(z[p+offset][d] for d in self.D) <= 1 + periodo_dias[p+offset]

        # for d in self.D:
        #     for k in self.aux_data.padroes_dias[d]:
        #         for curso, info in self.Tsem.items():
        #             offset = self.offset[curso] - 1
        #             for p, turmas in info.items():
        #                 self.model += xsum(x[i][j][k] for i in turmas for j in self.St[i] if k in self.Ri[i]) <= z[p+offset][d]

        # for curso, info in self.Tsem.items():
        #     offset = self.offset[curso]

        #     for pos, p in enumerate(info.keys()):
        #         self.model += xsum(z[pos+offset][d] for d in self.D) <= 1 + periodo_dias[pos+offset]

        # for d in self.D:
        #     for k in self.aux_data.padroes_dias[d]:
        #         for curso, info in self.Tsem.items():
        #             offset = self.offset[curso]
        #             for pos, (p, turmas) in enumerate(info.items()):
        #                 self.model += xsum(x[i][j][k] for i in turmas for j in self.St[i] if k in self.Ri[i]) <= z[pos+offset][d]
    
        for i in self.T:
            # padroes = self.data.turmas[i].padrao_atual
            # self.model += xsum(x[i][j][k] for j in self.St[i] for k in padroes) == 1
            k = self.data.turmas[i].padrao_atual.id
            self.model += xsum(x[i][j][k] for j in self.St[i]) == 1
            


