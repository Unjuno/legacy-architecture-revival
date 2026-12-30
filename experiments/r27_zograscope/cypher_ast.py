"""Bounded Cypher grammar used in R27 train-only mechanics study."""
from __future__ import annotations
import json, re

TOKEN = re.compile(r'\s+|"(?:[^"\\]|\\.)*"|(?:->|<-|<=|>=|<>)|[A-Za-z_][A-Za-z0-9_]*|\d+|[(),.\[\]:=\-]')

def tokenize(s: str) -> list[str]:
    out=[]; pos=0
    while pos < len(s):
        m=TOKEN.match(s,pos)
        if not m: raise ValueError(f"unrecognized token at offset {pos}")
        t=m.group(0); pos=m.end()
        if not t.isspace(): out.append(t)
    return out

class Parser:
    def __init__(self,tokens): self.t=tokens; self.i=0
    def peek(self): return self.t[self.i] if self.i<len(self.t) else None
    def pop(self,expected=None):
        got=self.peek()
        if got is None or (expected is not None and got.upper()!=expected.upper()):
            raise ValueError(f"expected {expected!r}, got {got!r} at token {self.i}")
        self.i+=1; return got
    def ident(self):
        x=self.pop()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",x): raise ValueError(f"expected identifier, got {x!r}")
        return x
    def expr(self):
        v=self.ident(); prop=None
        if self.peek()=='.': self.pop('.'); prop=self.ident()
        return [v,prop]
    def node(self):
        self.pop('('); var=self.ident(); self.pop(':'); label=self.ident(); cond=[]
        if self.peek() and self.peek().upper()=='WHERE':
            self.pop('WHERE')
            while True:
                lhs=self.expr(); self.pop('='); value=json.loads(self.pop())
                if not isinstance(value,str): raise ValueError('only string equality literals are in scope')
                cond.append([lhs,value])
                if self.peek() and self.peek().upper()=='AND': self.pop('AND')
                else: break
        self.pop(')'); return {"var":var,"label":label,"where":cond}
    def path(self):
        nodes=[self.node()]; rels=[]
        while self.peek()=='-':
            self.pop('-'); self.pop('['); self.pop(':'); rels.append(self.ident()); self.pop(']'); self.pop('-'); nodes.append(self.node())
        return {"nodes":nodes,"rels":rels}
    def parse(self):
        matches=[]
        while self.peek() and self.peek().upper()=='MATCH':
            self.pop('MATCH'); matches.append(self.path())
        if not matches: raise ValueError('query has no MATCH')
        self.pop('RETURN')
        if self.peek() and self.peek().upper()=='COUNT':
            self.pop('COUNT'); self.pop('('); self.pop('DISTINCT'); variable=self.ident(); self.pop(')'); ret={"kind":"count_distinct","var":variable}
        else: ret={"kind":"expr","value":self.expr()}
        order=None; limit=None
        if self.peek() and self.peek().upper()=='ORDER':
            self.pop('ORDER'); self.pop('BY'); e=self.expr(); direction=self.pop().upper()
            if direction not in ('ASC','DESC'): raise ValueError('order direction must be ASC/DESC')
            order={"value":e,"direction":direction}
        if self.peek() and self.peek().upper()=='LIMIT': self.pop('LIMIT'); limit=int(self.pop())
        if self.peek() is not None: raise ValueError(f"trailing token {self.peek()!r}")
        return {"matches":matches,"return":ret,"order":order,"limit":limit}

def parse(s: str): return Parser(tokenize(s)).parse()

def render(ast) -> str:
    clauses=[]
    for path in ast['matches']:
        nodes=path['nodes']; rels=path['rels']
        if len(nodes)!=len(rels)+1: raise ValueError('path arity mismatch')
        def node(n):
            text=f"({n['var']}:{n['label']}"
            for i,(lhs,value) in enumerate(n['where']):
                text += " WHERE " if i==0 else " AND "
                text += lhs[0] + (f".{lhs[1]}" if lhs[1] else "") + f" = {json.dumps(value,ensure_ascii=False)}"
            return text+")"
        out=node(nodes[0])
        for rel,n in zip(rels,nodes[1:]): out+=f"-[:{rel}]-"+node(n)
        clauses.append('MATCH '+out)
    r=ast['return']
    if r['kind']=='count_distinct': ret=f"RETURN COUNT(DISTINCT {r['var']})"
    else:
        v,p=r['value']; ret='RETURN '+v+(f'.{p}' if p else '')
    clauses.append(ret)
    if ast['order']:
        v,p=ast['order']['value']; clauses.append('ORDER BY '+v+(f'.{p}' if p else '')+' '+ast['order']['direction'])
    if ast['limit'] is not None: clauses.append('LIMIT '+str(ast['limit']))
    return '\n'.join(clauses)
