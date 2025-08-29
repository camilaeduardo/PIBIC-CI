import pandas as pd
import numpy as np

class Save_Results():

    def __init__(self, data, aux_data, solution = None) -> None:
        self.data = data
        self.aux_data = aux_data
        self.solution = []
        self.get_solution()
        self.get_relacao_salas()
        # self.get_relacao_periodos()

    def get_solution(self):

        with open('Dados/Solução.txt', 'r') as f:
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

            self.relacao_salas[self.data.salas[var[1]]].append(self.data.turmas[var[0]])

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