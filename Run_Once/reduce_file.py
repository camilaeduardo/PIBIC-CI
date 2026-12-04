import pandas as pd

turmas = pd.ExcelFile('Dados/Dados_CI.xlsx').parse('Turmas_2023.2')
salas = pd.ExcelFile('Dados/Dados_CI.xlsx').parse('Salas')

tamanhos = [0.2, 0.5, 0.7]

for tamanho in tamanhos:

    turmas_amostra = turmas.sample(frac=tamanho, random_state=42).sort_index()

    with pd.ExcelWriter(f'Dados/Dados_CI_{tamanho}.xlsx', engine='openpyxl') as writer:
        turmas_amostra.to_excel(writer, sheet_name='Turmas_2023.2', index=False)
        salas.to_excel(writer, sheet_name='Salas', index=False)