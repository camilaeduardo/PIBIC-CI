import pandas as pd
import numpy as np

class Save_Results():

    def __init__(self, data, aux_data, modelo, ano) -> None:
        self.data = data
        self.aux_data = aux_data
        self.solution = []
        self.modelo = modelo
        self.ano = ano
        self.get_solution()
        self.get_relacao_salas()
        # self.get_relacao_periodos()

    def get_solution(self):

        with open(f'Dados/Solução_{self.modelo}_{self.ano}.txt', 'r') as f:
            while True:
                line = f.readline()

                if not line:
                    break

                line = line.rstrip('\n')
                self.solution.append(line)

    def get_relacao_salas(self):
        lista_salas = [turma for turma in self.data.salas]
        self.relacao_salas = {key: [] for key in lista_salas}

        for var in self.solution:
            var = var.split('_')
            var.pop(0)
            var = [int(el) for el in var]

            self.data.turmas[var[0]].padrao_associado = self.aux_data.padroes[var[2]]
            self.data.turmas[var[0]].sala_associada = self.data.salas[var[1]]

            self.relacao_salas[self.data.salas[var[1]]].append(self.data.turmas[var[0]])

    def get_media_dias_por_periodo(self):
        total = 0
        periodos = 0
        for periodo in self.data.turmas_cursos_periodos.values():
            for turmas in periodo.values():
                dias = len(list(set(sum([self.data.turmas[turma].padrao_associado.used_days for turma in turmas], []))))
                total += dias
                periodos += 1

        return total / periodos

    def get_media_dias_professor(self, duas_ou_mais_materias=False):
        total = 0
        professores = 0

        for turmas in self.data.id_turmas_professores.values():
            if duas_ou_mais_materias and len(turmas) == 1:
                continue

            dias = len(list(set(sum([self.data.turmas[turma].padrao_associado.used_days for turma in turmas], []))))
            total += dias
            professores += 1

        return total / professores

    def get_media_turnos_alternados(self):
        total_materias = 0
        total_turno_errado = 0

        for periodo in self.data.turmas_cursos_periodos.values():
            for turmas in periodo.values():
                total_materias += len(turmas)

                for t in turmas:
                    turma = self.data.turmas[t]
                    padrao = turma.padrao_associado

                    if padrao.turno != turma.turno_prioritario:
                        total_turno_errado += 1

        return (1 - (total_turno_errado / total_materias)) * 100
    
    def get_media_turno_unico_por_dia(self):
        total = 0
        total_usado = 0
        mais_de_um_turno = 0
        p = 0

        for periodo in self.data.turmas_cursos_periodos.values():
            for turmas in periodo.values():
                p += 1
                dias = len(list(set(sum([self.data.turmas[turma].padrao_associado.used_days for turma in turmas], []))))

                dias_turnos = {}

                for turma in turmas:
                    padrao = self.data.turmas[turma].padrao_associado

                    for dia in padrao.used_days:
                        if dia not in dias_turnos:
                            dias_turnos[dia] = set()

                        dias_turnos[dia].add(padrao.turno)

                mais_de_um_turno += sum(
                    1 for turnos in dias_turnos.values()
                    if len(turnos) > 1
                )

                total += 5
                total_usado += dias

        return (mais_de_um_turno/total_usado) * 100

    def get_media_turno_unico_por_dia_professor(self, duas_ou_mais_materias=False):
            total = 0
            total_usado = 0
            mais_de_um_turno = 0
            p = 0
    
            for turmas in self.data.id_turmas_professores.values():
                    if duas_ou_mais_materias and len(turmas) == 1:
                        continue

                    p += 1
                    dias = len(list(set(sum([self.data.turmas[turma].padrao_associado.used_days for turma in turmas], []))))
    
                    dias_turnos = {}
    
                    for turma in turmas:
                        padrao = self.data.turmas[turma].padrao_associado
    
                        for dia in padrao.used_days:
                            if dia not in dias_turnos:
                                dias_turnos[dia] = set()
    
                            dias_turnos[dia].add(padrao.turno)
    
                    mais_de_um_turno += sum(
                        1 for turnos in dias_turnos.values()
                        if len(turnos) > 1
                    )
    
                    total += 5
                    total_usado += dias
    
            return mais_de_um_turno/total_usado * 100
    
    def get_media_estabilidade_turno_professor(self, duas_ou_mais_materias=False):
        estaveis = 0
        total = 0

        for turmas in self.data.id_turmas_professores.values():
            if duas_ou_mais_materias and len(turmas) == 1:
                continue

            total += 1

            turnos = set()

            for turma in turmas:
                padrao = self.data.turmas[turma].padrao_associado
                turnos.add(padrao.turno)

            if len(turnos) == 1:
                estaveis += 1

        return (estaveis / total) * 100
 
    def get_media_padroes_espelhados(self):
        padroes_total = 0
        padroes_espelhados = 0
        for turma in self.data.turmas:
            if turma.creditos != 4:
                continue

            if turma.padrao_associado.is_espelhado():
                padroes_espelhados += 1

            padroes_total += 1

        return padroes_espelhados / padroes_total


    def get_choques_professores(self):
        choques = {}

        for professor, turmas in self.data.id_turmas_professores.items():
            horarios = []

            for turma in turmas:
                padrao = self.data.turmas[turma].padrao_associado
                padrao.break_horario()
                horarios.append(set(padrao.horario_quebrado))

            choque = False

            for i in range(len(horarios)):
                for j in range(i + 1, len(horarios)):
                    if horarios[i].intersection(horarios[j]):
                        choque = True
                        break

                if choque:
                    break

            choques[professor] = choque

        sum_1 = sum(choques.values())

        # choques = {p: value for p, value in choques.items() if value}
        # print(choques)

        return sum_1

    def get_ocupacao_salas(self):
        ocupacao = 0
        total = 0
        for turma in self.data.turmas:
            ocupacao += turma.discentes / turma.sala_associada.capacidade
            total += 1

        return (ocupacao / total) * 100

    def get_atendimento_laboratorio(self):
        teve_lab = 0
        precisa_lab = 0

        for turma in self.data.turmas:
            if turma.sala == 'Lab':
                precisa_lab += 1
                if turma.sala_associada.tipo == 'Laboratório':
                    teve_lab += 1

        return (teve_lab / precisa_lab) * 100

    # def get_choques_periodos(self):
    #     choques = {}

    #     for periodo_id, periodo in self.data.turmas_cursos_periodos.items():
    #         for turmas in periodo.values():
    #             # Agrupa as turmas pelo código da disciplina
    #             disciplinas = {}

    #             for turma_id in turmas:
    #                 turma = self.data.turmas[turma_id]
    #                 disciplinas.setdefault(turma.codigo, []).append(turma)

    #             # Obtém os horários de cada turma
    #             horarios = {}

    #             for codigo, turmas_disciplina in disciplinas.items():
    #                 horarios[codigo] = []

    #                 for turma in turmas_disciplina:
    #                     padrao = turma.padrao_associado
    #                     padrao.break_horario()
    #                     horarios[codigo].append(set(padrao.horario_quebrado))

    #             # Verifica se cada disciplina tem pelo menos uma turma
    #             # sem conflito com as demais disciplinas
    #             periodo_em_choque = False

    #             for codigo, turmas_disciplina in horarios.items():
    #                 disciplina_sem_choque = False

    #                 for horario in turmas_disciplina:
    #                     tem_choque = any(
    #                         horario.intersection(outro_horario)
    #                         for outro_codigo, outros_horarios in horarios.items()
    #                         if outro_codigo != codigo
    #                         for outro_horario in outros_horarios
    #                     )

    #                     if not tem_choque:
    #                         disciplina_sem_choque = True
    #                         break

    #                 if not disciplina_sem_choque:
    #                     periodo_em_choque = True
    #                     break

    #             if periodo_em_choque:
    #                 choques[periodo_id] = True
    #             else:
    #                 choques[periodo_id] = False

    #     return sum(choques.values())

    def get_choques_periodos(self):
        choques = []

        for curso, periodo in self.data.turmas_cursos_periodos.items():
            for periodo_id, turmas in periodo.items():
                horarios = []

                for turma_id in turmas:
                    turma = self.data.turmas[turma_id]
                    padrao = turma.padrao_associado
                    padrao.break_horario()
                    horarios.append(set(padrao.horario_quebrado))

                periodo_em_choque = False

                for i in range(len(horarios)):
                    for j in range(i + 1, len(horarios)):
                        if horarios[i].intersection(horarios[j]):
                            periodo_em_choque = True
                            break

                    if periodo_em_choque:
                        break

                if periodo_em_choque:
                    choques.append((curso, periodo_id))

        return choques


    def get_turmas_compartilhadas(self):
        compartilhadas = 0

        for turma in self.data.turmas:
            if len(turma.cursos) > 1:
                compartilhadas += 1

        return compartilhadas

    def get_periodos(self):
        total = 0
        for periodos in self.data.turmas_cursos_periodos.values():
                total += len(periodos)

        return total

    # def get_media_turnos_por_dia_professores(self, duas_ou_mais_materias=False):
    #     total = 0
    #     professores = 0

    #     for turmas in self.data.id_turmas_professores.values():
    #         if duas_ou_mais_materias and len(turmas) == 1:
    #             continue

    #         dias = len(list(set(sum([self.data.turmas[turma].padrao_associado.used_days for turma in turmas], []))))
    #         dias = [self.data.turmas[turma].padrao_associado.turno for turma in turmas]
    #         total += dias
    #         professores += 1

    #     return total / professores

    # def get_relacao_periodos(self):
    #     lista_periodos = [turma.periodo for turma in self.data.turmas]
    #     self.relacao_periodos = {key: [] for key in lista_periodos}
        
    #     for var in self.solution:
    #         var = var.split('_')
    #         var.pop(0)
    #         var = [int(el) for el in var]

    #         self.relacao_periodos[self.data.turmas[var[0]].periodo].append(self.data.turmas[var[0]])       
    
    def clear_name(self, nome):
        caracteres_proibidos = ':\\/?*[]'
        for char in caracteres_proibidos:
            nome = nome.replace(char, '')
        return nome

    def getMatrix(self, turmas):
        matrix = np.full((16,5), np.nan, dtype=object)
        
        for q in turmas:
            horario_sigaa = self.data.turmas[q].padrao_associado.horario.split()

            for horario in horario_sigaa:
                if "M" in horario:
                    skip_horario = -1
                    turno = "M"

                elif "T" in horario:
                    skip_horario = 5
                    turno = "T"

                else:
                    skip_horario = 11
                    turno = "N"

                skip_dia = -2

                horario = horario.split(turno)

                lista = [list(horas) for horas in horario]
                lista = [[int(el) for el in elemento] for elemento in lista]

                lista[0] = [el + skip_dia for el in lista[0]]
                lista[1] = [el + skip_horario for el in lista[1]]

                if any(i < 0 or i >= matrix.shape[1] for i in lista[0]):
                    print("ERRO NO DIA!")
                    print("Turma:", self.data.turmas[q].nome)
                    print("Horário original:", self.data.turmas[q].padrao_associado.horario)
                    print("Horário processado:", horario)
                    print("Lista:", lista)

                # Verifica se algum horário está fora dos limites da matriz
                if any(j < 0 or j >= matrix.shape[0] for j in lista[1]):
                    print("ERRO NO HORÁRIO!")
                    print("Turma:", self.data.turmas[q].nome)
                    print("Horário original:", self.data.turmas[q].padrao_associado.horario)
                    print("Horário processado:", horario)
                    print("Lista:", lista)

                for i in lista[0]:
                    for j in lista[1]:
                        if pd.isna(matrix[j][i]):
                            matrix[j][i] = f"{self.data.turmas[q].nome}({self.data.turmas[q].turma})"
                        else:
                            matrix[j][i] += f"/{self.data.turmas[q].nome}({self.data.turmas[q].turma})"

        return matrix
    
    # def get_professor_matrix(self, professor):
    #     matrix = np.full((16,5), np.nan, dtype=object)
    #     turmas = self.data.id_turmas_professores[professor]

    #     for q in turmas:
    #         horario_sigaa = self.data.turmas[q].padrao_associado.horario.split()

    #         for horario in horario_sigaa:
    #             if "M" in horario:
    #                 skip_horario = -1
    #                 turno = "M"

    #             elif "T" in horario:
    #                 skip_horario = 5
    #                 turno = "T"

    #             else:
    #                 skip_horario = 11
    #                 turno = "N"

    #             skip_dia = -2

    #             horario = horario.split(turno)

    #             lista = [list(horas) for horas in horario]
    #             lista = [[int(el) for el in elemento] for elemento in lista]

    #             lista[0] = [el + skip_dia for el in lista[0]]
    #             lista[1] = [el + skip_horario for el in lista[1]]

    #             for i in lista[0]:
    #                 for j in lista[1]:
    #                     if pd.isna(matrix[j][i]):
    #                         matrix[j][i] = f"{self.data.turmas[q].nome}({self.data.turmas[q].turma})"
    #                     else:
    #                         matrix[j][i] += f"/{self.data.turmas[q].nome}({self.data.turmas[q].turma})"

    #     return matrix

    def get_relacao_matrix(self):
        matrix = np.full((len(self.data.turmas), 7), '', dtype=object)
        
        i = 0

        for sala, turmas in self.relacao_salas.items():
            for turma in turmas:
                matrix[i][0] = turma.nome
                matrix[i][1] = turma.turma
                matrix[i][2] = turma.padrao_associado.horario
                matrix[i][3] = turma.padrao_associado.peso
                matrix[i][4] = sala.tipo
                matrix[i][5] = turma.sala
                matrix[i][6] = turma.professor

                i += 1

        return matrix



    def write_excel(self):
        colunas_salas = ['Segunda-Feira', 'Terça-Feira', 'Quarta-Feira','Quinta-Feira', 'Sexta-Feira']
        linhas_salas = ['M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'N1', 'N2', 'N3', 'N4']
        colunas_relacao = ['Nome', 'Turma', 'Padrão', 'Peso_Padrão', 'Sala', 'Sala_Necessária', 'Professor']

        for curso, periodos in self.data.turmas_cursos_periodos.items():

            curso = curso.lower()

            curso = curso.replace(" ", "_")

            excel_file = f'Dados/Solucao_{curso}.xlsx'

            with pd.ExcelWriter(excel_file, engine='openpyxl', mode='w') as writer:
                for periodo, turmas in periodos.items():
                    if turmas == []: continue
                    matrix = self.getMatrix(turmas)

                    df_matrix = pd.DataFrame(matrix, columns = colunas_salas, index=linhas_salas)
                    df_matrix.to_excel(writer, sheet_name=str(periodo), index = True)

        excel_file = 'Dados/Solucao_relacao.xlsx'

        with pd.ExcelWriter(excel_file, engine='openpyxl', mode='w') as writer:
            matrix = self.get_relacao_matrix()

            df_matrix = pd.DataFrame(matrix, columns=colunas_relacao)
            df_matrix.to_excel(writer, sheet_name='Relacao', index=False)  

        excel_file = 'Dados/Solucao_professores.xlsx'

        with pd.ExcelWriter(excel_file, engine='openpyxl', mode='w') as writer:
                for professor, turmas in self.data.id_turmas_professores.items():
                    matrix = self.getMatrix(turmas)

                    df_matrix = pd.DataFrame(matrix, columns = colunas_salas, index=linhas_salas)
                    df_matrix.to_excel(writer, sheet_name=str(professor[:31]), index = True)      