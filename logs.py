from collections.abc import Sequence, Callable;

# --------------------------
# ----- BASE FUNCTIONS -----
# --------------------------

def readlogs(fp:str) -> list[str]:
    with open(fp, 'r') as file:
        nhead = False
        return [line.rstrip('\n') for line in file.readlines() if nhead or not(nhead:=line.startswith('Timestamp'))]


def writelogs(fp:str,group:Sequence[str],cl:bool=False) -> None:
    with open(fp, 'w' if cl else 'a', encoding='utf-8') as file:
        file.writelines(line.rstrip('\r\n')+'\n' for line in group)

def parselogs(logs:list[str]) -> list[list[str]]:
    nhead = False
    return [[field for field in line.split(maxsplit=7)] for line in logs if nhead or not(nhead:=line.startswith('Timestamp'))]


# ---------------------------
# ----- EXTRA FUNCTIONS -----
# ---------------------------

def catlog(line:str,groups:dict[str,list[str]],types:Sequence[str]) -> dict[str,list[str]]:
    for t in types:
        if t in line:
            groups[t].append(line)
            break
    return groups   # return for easy chaining


def grouplogs(logs:Sequence[str],types:Sequence[str]) -> dict[str,list[str]]:
    groups={t:[] for t in types}
    for line in logs:
        catlog(line,groups,types)
    return groups

def grouplogsfromfile(fp:str,types:Sequence[str]) -> dict[str,list[str]]:
    groups={t:[] for t in types}
    with open(fp, 'r') as file:
        for line in file:
            catlog(line.rstrip('\n'),groups,types)
    return groups


# ---------------------------
# ----- UTILITY/HELPERS -----
# ---------------------------

def forlistelem[T](ls:list[T],do:Callable[[T],object]) -> None:
    for e in ls: do(e)

