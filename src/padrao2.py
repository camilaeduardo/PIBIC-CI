class Padrao2:
    def __init__(self, horario=None, creditos=None, id=None, peso=None) -> None:
        self.horario = horario
        self.creditos = creditos
        self.id = id
        self.peso = peso
        self.horario_quebrado = []
        self.set_turno()
        self.set_used_days()

    def set_horario(self, horario):
        self.horario = horario

    def set_turno(self):
        if 'M' in self.horario:
            self.turno = 'M'
        elif 'T' in self.horario:
            self.turno = 'T'
        else:
            self.turno = 'N'

    def break_horario(self):
            
        horario_lista = self.horario.split()
        
        for horario in horario_lista:

            if 'M' in horario:
                self.turno = 'M'

            elif 'T' in horario:
                self.turno = 'T'

            else:
                self.turno = 'N'

            lista = horario.split(self.turno)

            for dia in lista[0]:
                for hora in lista[1]:
                    string = f'{dia}{self.turno}{hora}'
                    self.horario_quebrado.append(string)

    def set_used_days(self):
        self.used_days = list(self.horario.split(self.turno)[0])

    def is_sexta(self):
        return self.horario[0] == '6'
                    
    def __eq__(self, outro):
        return self.horario == outro.horario

    def is_espelhado(self):
        if self.creditos != 4:
            return False

        dias = self.horario.split(self.turno)[0]

        if len(dias) < 2:
            return False

        dia_1 = int(dias[0])
        dia_2 = int(dias[1])

        return dia_2 - dia_1 == 2