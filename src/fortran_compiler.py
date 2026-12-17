from lexer import lexer
from parser import parser
import sys

with open(sys.argv[1]) as file:
    codigo_fortran = file.read()
    codigo = parser.parse(codigo_fortran, lexer=lexer)
    print(codigo)



        