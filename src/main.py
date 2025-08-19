from aux_data import auxData
from data import Data
from formulacao2 import Formulacao
from save_results import Save_Results
from collections import Counter
import time

inicio = time.time()

data = Data()
data.load()

data.get_info_cursos()

aux_data = auxData(data)
aux_data.load()

aux_data.assign_padroes_turmas()

aux_data.choque_horarios()

aux_data.get_ids_padroes_creditos()

data.set_prioridade_turno()

for padrao in aux_data.padroes:
    print(padrao.id)
    print(padrao.horario)
    print(padrao.turno)

# formulacao = Formulacao(data, aux_data)

# formulacao.solve_model()

# fim = time.time()

# formulacao.save()

# tempo = fim - inicio 

# print(f'tempo: {tempo:.6f}')
            
# resultados = Save_Results(data, aux_data)

# resultados.write_excel()