"""Valida que el identificador de cada curso coincida con su área, semestre y posición en la malla."""

from curriculum import read_table

import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
cursos = read_table('cursos_malla')

for index, curso in cursos.iterrows():
    idtest = curso["area"] + str(curso["semestre"]).zfill(2) + str(curso["fila"]).zfill(2)
    if curso["id"] != idtest:
        print("Error en el id del curso", curso["id"], idtest)
