instructions_table = {
    "PUSH":{
        "INTEGER": "PUSHI",
        "REAL": "PUSHF",
        "STRING": "PUSHS",
        "GLOBAL": "PUSHG"
    },
    "WRITE": {
        "INTEGER": "WRITEI",
        "REAL": "WRITEF",
        "STRING": "WRITES"
    },
    "READ":{
        "GLOBAL": "READ"
    },
    "STORE": {
        "GLOBAL": "STOREG"
    },
    "+":{
        "INTEGER": "ADD",
        "REAL": "FADD",
    },
    "-":{
        "INTEGER": "SUB",
        "REAL": "FSUB",
    },
    "*":{
        "INTEGER": "MUL",
        "REAL": "FMUL",
    },
    "/":{
        "INTEGER": "DIV",
        "REAL": "FDIV",
    }
}

type_conversion_table = {
    "STRING": {
        "INTEGER": "ATOI",
        "REAL": "ATOF"
    },
    "INTEGER": {
        "STRING": "STRI",
        "REAL": "ITOF"
    },
    "REAL":{
        "INTEGER": "FTOI",
        "STRING": "STRF"
    }
}

types_conversion = {
    ("INTEGER", "INTEGER") : "INTEGER",
    ("REAL", "REAL") : "REAL",
    ("REAL", "INTEGER") : "REAL",
    ("INTEGER", "REAL") : "REAL"
}