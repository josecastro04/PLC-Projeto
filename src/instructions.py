instructions_table = {
    "PUSH":{
        "INTEGER": "PUSHI",
        "REAL": "PUSHF",
        "STRING": "PUSHS",
        "LOGICAL": "PUSHI",
        "GLOBAL": "PUSHG"
    },
    "WRITE": {
        "INTEGER": "WRITEI",
        "REAL": "WRITEF",
        "LOGICAL": "WRITEI",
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
    },
    "%":{
        "INTEGER": "MOD",
        "REAL": "MOD",
    },
    ".AND.":{
        "LOGICAL": "AND"
    },
    ".OR.":{
        "LOGICAL": "OR"
    },
    ".NOT.":{
        "LOGICAL": "NOT"
    },
    ".LE.":{
        "INTEGER": "INFEQ",
        "REAL": "FINFEQ"
    },
    ".LT.":{
        "INTEGER": "INF",
        "REAL": "FINF"
    },
    ".GE.":{
        "INTEGER": "SUPEQ",
        "REAL": "FSUPEQ"
    },
    ".GT.":{
        "INTEGER": "SUP",
        "REAL": "FSUP"
    },
    ".EQ.":{
        "INTEGER": "EQUAL",
        "REAL": "EQUAL"
    },
    ".NE.":{
        "INTEGER": "EQUAL\nNOT",
        "REAL": "EQUAL\nNOT"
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