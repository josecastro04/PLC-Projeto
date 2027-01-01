import ply.lex as lex
import re

tokens = ['PROGRAM', 'PRINT', 'READ', 'END', 'FUNCTION', 'RETURN', 'TYPE', 'POW', 
          'DO', 'GOTO', 'CONTINUE', 'IF', 'THEN', 'ELSEIF', 'ELSE', 'ENDIF', 'INT', 'REAL', 'LABEL',
          'NE', 'EQ','LE', 'LT', 'GT', 'GE', 'AND', 'OR', 'NOT','TRUE', 'FALSE',
          'VAR', 'STRING', 'MOD']

literals = "=*,()+-/"

def t_COMMENT(t):
    r'^(C|\*).*$'

t_NE = r'\.NE\.'
t_EQ = r'\.EQ\.'
t_LT = r'\.LT\.'
t_LE = r'\.LE\.'
t_GT = r'\.GT\.'
t_GE = r'\.GE\.'
t_AND = r'\.AND\.'
t_OR = r'\.OR\.'
t_NOT = r'\.NOT\.'
t_FALSE = r'\.FALSE\.'
t_TRUE = r'\.TRUE\.'
t_VAR = r'[a-zA-Z0-9_]+'

def t_MOD(t):
    r'MOD'
    return t

def t_PROGRAM(t):
    r'PROGRAM'
    return t

def t_PRINT(t):
    r'PRINT'
    return t

def t_READ(t):
    r'READ'
    return t

def t_ENDIF(t):
    r'ENDIF|END IF'
    return t

def t_END(t):
    r'END'
    return t

def t_FUNCTION(t):
    r'FUNCTION'
    return t

def t_RETURN(t):
    r'RETURN'
    return t

def t_DO(t):
    r'DO'
    return t

def t_GOTO(t):
    r'GOTO'
    return t

def t_CONTINUE(t):
    r'CONTINUE'
    return t

def t_IF(t):
    r'IF'
    return t

def t_THEN(t):
    r'THEN'
    return t

def t_ELSEIF(t):
    r'ELSE IF|ELSEIF'
    return t

def t_ELSE(t):
    r'ELSE'
    return t

def t_TYPE(t):
    r'INTEGER|LOGICAL|REAL'
    return t

def t_POW(t):
    r'\*\*'
    return t

def t_REAL(t):
    r'\d+\.\d+'
    t.value = float(t.value)
    return t

def t_INT(t):
    r'\d+'
    t.value = int(t.value)
    if t.lexpos - t.lexer.line_start < 5:
        t.type = 'LABEL'
    return t

def t_STRING(t):
    r'\'[^\']*\''
    t.value = re.sub(r'\"', '\\\"', t.value)
    t.value = '"' + t.value[1:-1] + '"'
    return t

t_ignore = " \t&"

def t_newline(t):
    r'\n'
    t.lexer.lineno += 1
    t.lexer.line_start = t.lexer.lexpos

def t_error(t):
    print(f'Invalid Character: {t.value[0]}')
    t.lexer.skip(1)


lexer = lex.lex(reflags=re.VERBOSE | re.MULTILINE)
lexer.line_start = 0
