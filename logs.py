from collections.abc import Sequence, Callable;
import re

# ----------------------
# ----- FIELDS MAP -----
# ----------------------

FIELDS: list[str] = ['DATE','TIME','THREAD','TYPE','ACTIVITY','PID','TTL','MSG']
FIELDMAP: dict[str,int] = {FIELDS[i]:i for i in range(len(FIELDS))}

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

LOGPATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}\s+"
    r"\d{2}:\d{2}:\d{2}(?:\.\d+)?[+-]\d{4}\s"
)

def parselogs(logs:list[str]) -> list[list[str]]:
    parsed = []
    head = True

    for line in logs:
        if head:
            head = not(line.startswith('Timestamp'))
            if not(head): continue

        fields = line.split(maxsplit=7)

        if LOGPATTERN.match(line) and len(fields) >= 7:
            # Ensure msg field exists
            if len(fields)==7: fields.append('')
            parsed.append(fields)

        elif parsed and line:
            # For continuations of prev log msgs -> line breaks
            msg = parsed[-1][FIELDMAP['MSG']]
            parsed[-1][FIELDMAP['MSG']] = f'{msg}\n{line}' if msg else line

    return parsed


def filterlogs(logs:list[list[str]], field:str, comp:Callable[[str],bool]) -> list[list[str]]:
    return [] if field not in FIELDS else ((fi:=FIELDMAP[field]),lf:=len(FIELDS),[log for log in logs if (len(log) == lf) and comp(log[fi])])[-1]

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

