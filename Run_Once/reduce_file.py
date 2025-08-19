import pandas as pd

turmas = pd.ExcelFile('Dados/Dados_CI.xlsx').parse('Turmas')
salas = pd.ExcelFile('Dados/Dados_CI.xlsx').parse('Salas')

# turmas = turmas[turmas['Creditos'].isin([2,4])]

turmas = turmas.sample(frac=0.2, random_state=42).sort_index()

with pd.ExcelWriter('Dados/Dados_CI_filter.xlsx', engine='openpyxl') as writer:
    turmas.to_excel(writer, sheet_name='Turmas', index=False)
    salas.to_excel(writer, sheet_name='Salas', index=False)