import ply.yacc as yacc
from lexer import tokens
import instructions

vars_table = {}
go_to_labels = []
statement_labels = []

#Algumas funções auxiliares
def get_index_dict(dict, key):
    return list(dict.keys()).index(key)

def code_conversion(type):
    t1, t2 = type
    return instructions.type_conversion_table[t2][t1] + "\n" if t1 != t2 else ""

def constant_folding(ast):

    #TODO: corrigir para dar certo quando alteramos o valor da variavel dentro de dois ramos de um if
    if not isinstance(ast, tuple):
        ast_type = None
        if isinstance(ast, str):
            if vars_table[ast]["value"] is not None:
                ast_type = vars_table[ast]["type"]
                ast = vars_table[ast]["value"]
        else:
            if isinstance(ast, bool):
                ast_type = "LOGICAL"
            elif isinstance(ast, int):
                ast_type = "INTEGER"
            else:
                ast_type = "REAL"
        return ast, ast_type

    symbol, left, right = ast
    right_node, right_type = constant_folding(right)
    left_node, left_type = constant_folding(left)

    if right_type is not None and left_type is not None:
        result = 0
        if symbol == '+':
            result = left_node + right_node
        elif symbol == '-':
            result = left_node - right_node
        elif symbol == '*':
            result = left_node * right_node
        elif symbol == '/':
            result = left_node / right_node
        elif symbol == '**':
            result = left_node ** right_node

        result_type = instructions.types_conversion[(left_type, right_type)]
        if result_type == "INTEGER":
            result = int(result)
        else:
            result = float(result)
        return result, result_type

    return ast, None

def code_exp(opers):
    code = ""

    if not isinstance(opers, tuple):
        if isinstance(opers, bool):
            oper_type = "LOGICAL"
            code += f"{instructions.instructions_table["PUSH"][oper_type]} {1 if opers else 0}\n"
        elif isinstance(opers, (int, float)):
            oper_type = "INTEGER" if isinstance(opers, int) else "REAL"
            code += f"{instructions.instructions_table["PUSH"][oper_type]} {opers}\n"
        else:
            oper_type = vars_table[opers]["type"]
            code += f"{instructions.instructions_table["PUSH"]["GLOBAL"]} {get_index_dict(vars_table, opers)}\n"

        return code, oper_type

    symbol, left, right = opers
    left_code, left_type = code_exp(left)

    if right is not None:
        right_code, right_type = code_exp(right)
        if symbol not in ('.AND.','.OR.'):
            symbol_type = instructions.types_conversion[(left_type, right_type)]

            if left_type != symbol_type:
                left_code += instructions.type_conversion_table[left_type][symbol_type] + '\n'

            if right_type != symbol_type:
                right_code += instructions.type_conversion_table[right_type][symbol_type] + '\n'
        else:
            if right_type != "LOGICAL" or left_type != "LOGICAL":
                raise TypeError(f"{symbol} requires LOGICAL operands")

            symbol_type = "LOGICAL"
    else:
        right_code = ""
        symbol_type = "LOGICAL"
        if left_type != "LOGICAL":
            raise TypeError(f"{symbol} require LOGICAL operand")

    code = left_code + right_code + instructions.instructions_table[symbol][symbol_type] + "\n"
    
    if symbol in ('.LE.', '.LT.', '.GE.', '.GT.', '.EQ.', '.NE.'):
        symbol_type = "LOGICAL"    
    return code, symbol_type

#Label counter
counter = 0

def new_label(name):
    global counter
    counter += 1

    return f'{name}{counter}'

def if_code_gen(if_statements):
    if isinstance(if_statements, str):
        return if_statements

    last_label = new_label('last') 

    code, next_label = next_node_code_gen(if_statements, last_label)
    if next_label:
        code += f'{next_label}:\n'
    return code + f'{last_label}:\n'


def next_node_code_gen(if_statements, label):
    left, state, right = if_statements

    if state in (0, 8):
        code, next_label = next_node_code_gen(left, label)
        return code + if_code_gen(right), next_label

    code = ''
    if right is not None:
        code, next_label = next_node_code_gen(right, label)
        code += f'JUMP {label}\n{next_label}:\n'
    if left is None:
        return code, None
    next_label = new_label('next')

    #TODO: se tiver tempo aplicar o constant folding neste caso
    
    code_gen, _ = code_exp(left)

    code += code_gen

    return code + f'JZ {next_label}\n', next_label


def header_do_gen(header, label):
    do_label, init, end, step = header

    control_var, control_var_statements = init

    if label != do_label:
        raise Exception("Labels do not match!")

    do_label = new_label(f'do_{do_label}_')

    if vars_table[control_var]["value"] is not None and isinstance(end, (int, float)):
        if step > 0 and init < end or step < 0 and init > end or step == 0:
            return None, ""

    code = f'{control_var_statements}'
    code += f'{do_label}:\n'

    expression = []

    if step > 0:
        expression = ['.LE.', control_var, end]
    else:
        expression = ['.GE.', control_var, end]

    code_gen, _ = code_exp(tuple(expression))

    code += code_gen

    end_label = new_label("end_do")
    code += 'JZ ' + end_label + '\n'


    code_control_var, _ = code_exp(('+', control_var, step))
    code_control_var += f'STOREG {get_index_dict(vars_table, control_var)}\n'

    return code, code_control_var, do_label, end_label


def atr_gen(ast):
    var, exp = ast
    
    if var not in vars_table:
        #TODO: Erro
        print("ERRO: variavel não inicializada")
    
    ##ast_optimized, _ = constant_folding(exp)
    code_expressions, code_type = code_exp(exp); 
    
    types = (vars_table[var]["type"] ,code_type)

    #TODO: Associar um valor inteiro/real um logical ou vice-versa

    #TODO: Constant Folding retirado porque estava a dar conflitos nos ciclos
    #if not isinstance(ast_optimized, (tuple, str)):
    #    vars_table[var]["value"] = ast_optimized

    return f"{code_expressions}{code_conversion(types)}{instructions.instructions_table["STORE"]["GLOBAL"]} {get_index_dict(vars_table, var)}\n"

#Fim das funções auxiliares

def p_start(p):
    r"""
        START : PROGRAM VAR Statements END
    """

    for label in go_to_labels:
        if label not in statement_labels:
            raise Exception(f"{label} does not exists")

    p[0] = f"START\n{p[3]}STOP"

def p_statements_n(p):
    r"""
        Statements : Statements Statement
    """
    p[0] = f"{p[1]}{p[2]}"

def p_statements(p):
    r"""
        Statements : Statement
    """
    p[0] = p[1]

def p_label_statements(p):
    r"""
        Statement : LABEL Statement
    """


    if p[1] in statement_labels:
        raise Exception(f"Label {p[1]} already exists")
    
    statement_labels.append(p[1])

    p[0] = f"{p[1]}:\n{p[2]}\n"

def p_statement_goto(p):
    r"""
        Statement : GOTO INT
    """

    go_to_labels.append(p[2])

    p[0] = f"JUMP {p[2]}\n"

def p_statement_declare(p):
    r"""
        Statement : TYPE Vars
    """
    code = ""
    for var in p[2]:
        if var in vars_table:
            raise ValueError("Erro: Variavel definida mais do que uma vez ({var})")
        vars_table[var] = {}
        vars_table[var]["type"] = p[1]
        vars_table[var]["value"] = None
        code += f"{instructions.instructions_table["PUSH"][p[1]]} 0\n"
    
    p[0] = code 

def p_statement_print(p):
    r"""
        Statement : PRINT '*' ',' Params
    """

    code = ""
    for param in p[4]:
        if param in vars_table:
            code += f"{instructions.instructions_table["PUSH"]["GLOBAL"]} {get_index_dict(vars_table, param)}\n"
            code += instructions.instructions_table["WRITE"][vars_table[param]["type"]] + "\n"
        else:
            code += f"{instructions.instructions_table["PUSH"]["STRING"]} {param}\n"
            code += instructions.instructions_table["WRITE"]["STRING"] + "\n"

    p[0] = code

def p_statement_read(p):
    r"""
        Statement : READ '*' ',' Vars
    """
    code = ""

    for var in p[4]:
        if var not in vars_table:
            #TODO: ERRO
            print("ERRO: variavel não inicializada")
        vars_table[var]["value"] = None
        code += instructions.instructions_table["READ"]["GLOBAL"] + "\n"
        code += instructions.type_conversion_table["STRING"][vars_table[var]["type"]] + "\n"
        code += f"{instructions.instructions_table["STORE"]["GLOBAL"]} {get_index_dict(vars_table, var)}\n"
    p[0] = code

def p_statement_atr(p):
    r"""
        Statement : Atr
    """

    p[0] = atr_gen(p[1]) 

def p_statement_endif(p):
    r"""
        Statement : ElseStatement Statements ENDIF
                  | IfStatement Statements ENDIF
    """

    params = (p[1], 8, p[2])

    code = if_code_gen(params)
    
    p[0] = code
    
def p_statement_else(p):
    r"""
        ElseStatement : ElifStatement ELSE
    """
    p[0] = (None, 4, p[1])

def p_statement_elseif(p):
    r"""
        ElifStatement : IfStatement Statements 
    """
    p[0] = (p[1], 0, p[2])

def p_statement_n_if(p):
    r"""
        IfStatement : ElifStatement ELSEIF '(' Cond ')' THEN
    """
    p[0] = (p[4], 2, p[1])

def p_statement_if(p):
    r"""
        IfStatement : IF '(' Cond ')' THEN
    """
    p[0] = (p[3], 1, None)

def p_statement_end_do(p):
    r"""
        Statement : DoBranch Statements LABEL CONTINUE
    """

    go_to_labels.append(p[3])
    code, code_control_var, do_label, end_do_label = header_do_gen(p[1], p[3])

    if code is not None:
        code += p[2] + f'\n{p[3]}:\n{code_control_var}\nJUMP {do_label}\n{end_do_label}:\n'
        p[0] = code
    else:
        p[0] = ""
    

def p_statement_dobranch(p):
    r"""
        DoBranch : DoStep
                 | DoStatement
    """
    if len(p[1]) == 3:
        p[1].append(1)

    p[0] = tuple(p[1])

def p_statement_do_step(p):
    r"""
        DoStep : DoStatement ',' Exp
    """
    step, _ = constant_folding(p[3])
    p[0] = p[1] + [step]

def p_statement_do(p):
    r"""
        DoStatement : DO INT Atr ',' Exp
    """

    if p[2] in statement_labels:
            raise Exception(f"Label {p[2]} already exists")
        
    statement_labels.append(p[2])

    var, _ = p[3]

    code_exp_atr = atr_gen(p[3])

    atr = (var, code_exp_atr)

    constant, _ = constant_folding(p[5])

    p[0] = [p[2], atr , constant]

def p_atr(p):
    r"""
        Atr : VAR '=' Cond
    """
    p[0] = (p[1], p[3])

def p_cond_or(p):
    r"""
        Cond : Cond OR Tlogico
    """
    p[0] = (p[2], p[1], p[3])

def p_cond(p):
    r"""
        Cond : Tlogico
    """
    p[0] = p[1]

def p_tlogico_and(p):
    r"""
        Tlogico : Tlogico AND Flogico
    """
    p[0] = (p[2], p[1], p[3])

def p_tlogico(p):
    r"""
        Tlogico : Flogico
    """
    p[0] = p[1]

def p_flogico_not(p):
    r"""
        Flogico : NOT Flogico
    """
    p[0] = (p[1], p[2], None)

def p_flogico(p):
    r"""
        Flogico : ExpRel
    """
    p[0] = p[1]

def p_flogico_true(p):
    r"""
        Flogico : TRUE
    """
    p[0] = True

def p_flogico_false(p):
    r"""
        Flogico : FALSE
    """
    p[0] = False

def p_exprel_oper(p):
    r"""
        ExpRel : ExpRel Oper Exp
    """
    p[0] = (p[2], p[1], p[3])

def p_exprel(p):
    r"""
        ExpRel : Exp
    """
    p[0] = p[1]

def p_opers(p):
    r"""
       Oper : NE
            | EQ
            | LE
            | LT
            | GT
            | GE 
    """
    p[0] = p[1]

def p_exp_plus(p):
    r"""
        Exp : Exp '+' Termo
    """
    p[0] = (p[2], p[1], p[3])

def p_exp_minus(p):
    r"""
        Exp : Exp '-' Termo
    """
    p[0] = (p[2], p[1], p[3])

def p_exp(p):
    r"""
        Exp : Termo
    """
    p[0] = p[1]

def p_termo_mul(p):
    r"""
        Termo : Termo '*' Elemento
    """
    p[0] = (p[2], p[1], p[3])

def p_termo_div(p):
    r"""
        Termo : Termo '/' Elemento
    """
    p[0] = (p[2], p[1], p[3])

def p_termo(p):
    r"""
        Termo : Elemento
    """
    p[0] = p[1]

def p_elemento_pow(p):
    r"""
        Elemento : Fator POW Elemento
    """
    p[0] = (p[2], p[1], p[3])

def p_elemento(p):
    r"""
        Elemento : Fator
    """
    p[0] = p[1]

def p_fator_var(p):
    r"""
        Fator : VAR
    """
    if p[1] not in vars_table:
        raise ValueError(f"ERRO: variavel não inicializada ({p[1]})")
    
    p[0] = p[1]

def p_fator_num(p):
    r"""
        Fator : Num
    """
    p[0] = p[1]

def p_fator_neg(p):
    r"""
        Fator : '-' Fator
    """

    p[0] = ('*', -1, p[2])

def p_fator_pos(p):
    r"""
        Fator : '+' Fator
    """

    p[0] = ('*', 1, p[2])

def p_fator_exp(p):
    r"""
        Fator : '(' Cond ')'
    """
    p[0] = p[2]

def p_fator_mod(p):
    r"""
        Fator : MOD '(' Exp ',' Exp ')'
    """

    p[0] = ('%', p[3], p[5])

def p_num_int(p):
    r"""
        Num : INT
    """

    p[0] = p[1]

def p_num_real(p):
    r"""
        Num : REAL
    """

    p[0] = p[1]

def p_params_n(p):
    r"""
        Params : Params ',' Param
    """
    p[1].append(p[3])
    p[0] = p[1]

def p_params(p):
    r"""
        Params : Param
    """
    p[0] = [p[1]]

def p_param_string(p):
    r"""
        Param : STRING
    """
    p[0] = p[1]

def p_param_vars(p):
    r"""
        Param : VAR
    """
    p[0] = p[1]

def p_vars_n(p):
    r"""
        Vars : Vars ',' VAR
    """
    p[1].append(p[3])
    p[0] = p[1]
def p_vars(p):
    r"""
        Vars : VAR
    """
    p[0] = [p[1]]


def p_error(p):
    print(f"Erro sintático na leitura do token {p}")

parser = yacc.yacc(debug=True, write_tables=False)