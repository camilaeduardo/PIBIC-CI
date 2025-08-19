import numpy as np

def get_horarios(num_aulas):
  horarios = [1,2,3,4,5]
  turnos = ['M', 'T']
  horas = []

  if num_aulas == 2:
      for turno in turnos:
        for i in range(0, len(horarios) - 1, 2):
            if turno != 'N':
                i += 1

            horas.append(f'{turno}{horarios[i]}{horarios[i+1]}')

  else:
    horarios.append(6)

    for turno in turnos:
      for i in range(0, len(horarios) - 2):
        if turno == 'N' and i == 2:
          break
        horas.append(f'{turno}{horarios[i]}{horarios[i+1]}{horarios[i+2]}')

  return horas

def get_possibilities(creditos):
  dias = [2,3,4,5,6]
  resposta = []

  if creditos == 2:
    horas = get_horarios(2)

    for dia in dias:
      for hora in horas:
        resposta.append(f'{dia}{hora}')

  elif creditos == 3:
    horas = get_horarios(3)

    for dia in dias:
      for hora in horas:
        if '1' in hora: continue
        
        resposta.append(f'{dia}{hora}')

  else:
    dias_2 = []

    for i in range(len(dias)):
      for j in range(i + 1, len(dias)):
        dias_2.append(f'{dias[i]}{dias[j]}')

    if creditos == 4:
      horas = get_horarios(2)
      for i in range(len(dias_2)):
        for hora in horas:
          days = list(dias_2[i])
          days = [int(dia) for dia in days]
          if days[1] - days[0] == 2:
            resposta.append(f'{dias_2[i]}{hora}')

    else:
      horas_dia = [2,3]
      horas = []
      dias_2 = list(dias_2)

      for hora in horas_dia:
        horarios = get_horarios(hora)
        horarios = horarios[:-2]
        horas.append(horarios)

      for q in range(len(dias_2)):
        for i in range(len(horas[0])):
          for j in range(2*i, 2*i + 2):
            resposta.append(f'{dias_2[q][0]}{horas[0][i]} {dias_2[q][1]}{horas[1][j]}')
            resposta.append(f'{dias_2[q][0]}{horas[1][j]} {dias_2[q][1]}{horas[0][i]}')

  return resposta

creditos = [2,3,4]
padroes_por_credito = []

for credito in creditos:
  padroes = get_possibilities(credito)
  padroes_por_credito.append(padroes)

resposta = [[f'{padroes_por_credito[i][j]}' for j in range(len(padroes_por_credito[i]))] for i in range(len(padroes_por_credito))]

with open('Dados/Padroes_Por_Credito.txt', 'w') as f:
  for padroes in resposta:
    f.write(', '.join(padroes))
    f.write('\n')

resposta = [elemento for lista in resposta for elemento in lista]

with open('Dados/Padroes.txt', 'w') as f:
  for padrao in resposta:
    f.write(f'{padrao}\n')