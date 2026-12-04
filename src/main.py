from aux_data import auxData
from data import Data
from formulacao2 import Formulacao
from save_results import Save_Results
from collections import Counter
import time
import statistics


resultados_todos = []
periodos = ["2023.1", "2023.2", "2024.1", "2024.2", "2025.1", "2025.2", "2026.1", "2026.2"]
modelo = 'atual'
# modelo = 'base'
# modelo = 'turno_periodos'
# modelo = 'turno_prof'
# modelo = 'dias_periodos'
# modelo = 'dias_prof'
# periodos = ["2024.1"]

for ano in periodos:
    data = Data()
    data.load(ano, None)

    data.get_info_cursos()

    aux_data = auxData(data)
    aux_data.load(ano)

    aux_data.assign_padroes_turmas()

    aux_data.choque_horarios()

    aux_data.get_ids_padroes_creditos()

    data.set_prioridade_turno()

    aux_data.set_padroes_dias()

    data.set_prioridade_dias_professores()

    data.set_id_periodos()

    data.set_prioridade_turno_professores()

    aux_data.set_padrao_atual()

    # print(ano)

    # for turma in data.turmas:
    #     if turma.padrao_atual is None:
    #         print('problema')
    #         print(turma.horario_atual)

    # print()

    # padroes_turnos = {'M': 0, 'T': 0}

    # for p in aux_data.padroes:
    #     padroes_turnos[p.turno] += 1

    # print('ano')
    # print('padroes')
    # print(padroes_turnos)

    # print(ano)
    # lab = 0
    # turmas_por_credito = dict()
    # turmas_por_credito['2'] = 0
    # turmas_por_credito['3'] = 0
    # turmas_por_credito['4'] = 0

    # for turma in data.turmas:
    #     turmas_por_credito[str(turma.creditos)] += 1
    #     if turma.sala == 'Lab':
    #         lab += 1

    # print(f'turmas com laboratório: {lab}')
    # print('creditos:')
    # print(turmas_por_credito)
    # print()

    formulacao = Formulacao(data, aux_data, modelo, ano)
    # formulacao.save_model()
    inicio = time.time()

    formulacao.solve_model()

    fim = time.time()

    formulacao.save()
    formulacao.save_solution()

    tempo = fim - inicio 

#     # # # print(f'tempo: {tempo:.6f}')
                
    resultados = Save_Results(data, aux_data, modelo, ano)

    resultado_periodo = dict()
    resultado_periodo['ano'] = ano
    # resultado_periodo['tempo'] = tempo
    resultado_periodo['funcao_objetivo'] = f'{formulacao.model.objective_value:.2f}'
    # resultado_periodo['quantidade_variaveis'] = len(formulacao.model.vars)
    # resultado_periodo['quantidade_restricoes'] = len(formulacao.model.constrs)
    resultado_periodo['quantidade_turmas'] = len(data.turmas)
    resultado_periodo['quantidade_professores'] = len(data.nomes_professores)
    resultado_periodo['turmas_compartilhadas'] = resultados.get_turmas_compartilhadas()
    resultado_periodo['periodos'] = resultados.get_periodos()
    resultado_periodo['media_dias_periodo'] = resultados.get_media_dias_por_periodo()
    resultado_periodo['media_dias_professor'] = resultados.get_media_dias_professor(duas_ou_mais_materias=False)
    resultado_periodo['media_dias_professor_2'] = resultados.get_media_dias_professor(duas_ou_mais_materias=True)
    resultado_periodo['media_dois_turnos_por_dia_periodo'] = resultados.get_media_turno_unico_por_dia()
    resultado_periodo['media_dois_turnos_por_dia_professor'] = resultados.get_media_turno_unico_por_dia_professor(duas_ou_mais_materias=False)
    resultado_periodo['media_dois_turnos_por_dia_professor_dois'] = resultados.get_media_turno_unico_por_dia_professor(duas_ou_mais_materias=True)

    resultado_periodo['media_padroes_espelhados'] = resultados.get_media_padroes_espelhados()
    resultado_periodo['choque_professores'] = resultados.get_choques_professores()
    resultado_periodo['choque_periodos'] = resultados.get_choques_periodos()
    resultado_periodo['num_choque_periodos'] = len(resultados.get_choques_periodos())
    resultado_periodo['estabilidade_turno_professor'] = resultados.get_media_estabilidade_turno_professor(duas_ou_mais_materias=False)
    resultado_periodo['estabilidade_turno_professor_2'] = resultados.get_media_estabilidade_turno_professor(duas_ou_mais_materias=True)
    resultado_periodo['turnos_alternados'] = resultados.get_media_turnos_alternados()

    resultado_periodo['media_ocupacao_salas'] = resultados.get_ocupacao_salas()
    resultado_periodo['media_atendimento_laboratorio'] = resultados.get_atendimento_laboratorio()

    resultados_todos.append(resultado_periodo)

#     # print(resultados.get_choques_professores())

#     # resultados.write_excel()

def get_estatisticas(resultados, chave):
    valores = [d[chave] for d in resultados]

    media = statistics.mean(valores)
    desvio = statistics.stdev(valores)

    return media, desvio

chaves = ['estabilidade_turno_professor', 'media_ocupacao_salas', 'media_atendimento_laboratorio', 'media_dias_periodo', 'media_dias_professor', 'media_padroes_espelhados', 'media_dois_turnos_por_dia_periodo', 'media_dois_turnos_por_dia_professor', 'turnos_alternados']
# chaves = ['turnos_alternados']
with open(f'Dados/resultados_{modelo}.txt', 'w', encoding='utf-8') as f:
    for resultado in resultados_todos:
        for key, value in resultado.items():
            if isinstance(value, (int, float)):
                value = f'{value:.2f}'

            elif isinstance(value, tuple):
                value = tuple(f'{v:.2f}' for v in value)

            f.write(f'{key} = {value}\n')

        f.write('\n')
    f.write('\n')
    for c in chaves:
        media, desvio = get_estatisticas(resultados_todos, c)
        f.write(f'MÉDIA TOTAL ({c}) = {media:.2f} ({desvio:.2f})\n')