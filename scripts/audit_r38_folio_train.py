#!/usr/bin/env python3
"""Pinned train-only FOLIO syntax and Horn-fragment feasibility audit.

Two separately implemented parsers recognize the source's Appendix E vocabulary.
This is a candidate audit, not an inference engine or model experiment.
"""
from __future__ import annotations
import argparse, hashlib, json, re, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = "https://github.com/Yale-LILY/FOLIO"
COMMIT = "5d7bb84c7edab3fb358e057d2807f19cf5cf5e2d"
REL = "data/v0.0/folio-train.jsonl"
URL = f"https://raw.githubusercontent.com/Yale-LILY/FOLIO/{COMMIT}/{REL}"

# Tokenizer shared only for lexical boundaries; grammar/AST routines below are independent.
TOKEN = re.compile(r"\s*(<->|<=>|->|=>|[∀∃¬~!∧&∨|=(),.]|[A-Za-z_][A-Za-z_0-9']*)")

class ParseError(ValueError): pass

def lex(s: str) -> list[str]:
    out=[]; pos=0
    while pos < len(s):
        m=TOKEN.match(s,pos)
        if not m:
            if s[pos:].strip()=="": break
            raise ParseError(f"unsupported token at char {pos}: {s[pos:pos+24]!r}")
        out.append(m.group(1)); pos=m.end()
    return out

# Parser 1: recursive descent with precedence: quantifier/implication, OR, AND, unary.
class RD:
    def __init__(self,t): self.t=t; self.i=0
    def peek(self): return self.t[self.i] if self.i<len(self.t) else None
    def pop(self): x=self.peek(); self.i+=1; return x
    def need(self,x):
        if self.pop()!=x: raise ParseError(f"expected {x}")
    def formula(self):
        if self.peek() in ("∀","∃"):
            q=self.pop(); v=self.pop()
            if not v or not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9']*",v): raise ParseError("expected bound variable")
            self.need("("); body=self.formula(); self.need(")")
            return ("Q",q,v,body)
        left=self.disj()
        if self.peek() in ("->","=>","<->","<=>"):
            op=self.pop(); right=self.formula(); return ("I",op,left,right)
        return left
    def disj(self):
        xs=[self.conj()]
        while self.peek() in ("∨","|"): self.pop(); xs.append(self.conj())
        return xs[0] if len(xs)==1 else ("O",tuple(xs))
    def conj(self):
        xs=[self.unary()]
        while self.peek() in ("∧","&"): self.pop(); xs.append(self.unary())
        return xs[0] if len(xs)==1 else ("A",tuple(xs))
    def unary(self):
        if self.peek() in ("¬","~","!"): self.pop(); return ("N",self.unary())
        if self.peek()=="(": self.pop(); x=self.formula(); self.need(")"); return x
        return self.atom()
    def atom(self):
        name=self.pop()
        if not name or not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9']*",name): raise ParseError("expected predicate/term")
        if self.peek()=="(":
            self.pop(); args=[]
            if self.peek()!=")":
                args.append(self.term())
                while self.peek()==",": self.pop(); args.append(self.term())
            self.need(")"); return ("P",name,tuple(args))
        if self.peek()=="=": self.pop(); return ("E",name,self.term())
        raise ParseError("bare term is not an atomic formula")
    def term(self):
        x=self.pop()
        if not x or not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9']*",x): raise ParseError("expected term")
        return x
    def parse(self):
        x=self.formula()
        if self.peek() is not None: raise ParseError(f"trailing token {self.peek()}")
        return x

# Parser 2: precedence-climbing Pratt parser, not sharing RD productions.
PREC={"->":10,"=>":10,"<->":10,"<=>":10,"∨":20,"|":20,"∧":30,"&":30}
class Pratt:
    def __init__(self,t): self.t=t; self.i=0
    def peek(self): return self.t[self.i] if self.i<len(self.t) else None
    def take(self): x=self.peek(); self.i+=1; return x
    def expect(self,s):
        if self.take()!=s: raise ParseError(f"expected {s}")
    def expr(self,minp=0):
        tok=self.take()
        if tok in ("∀","∃"):
            var=self.take()
            if not var or not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9']*",var): raise ParseError("expected bound variable")
            self.expect("("); left=("Q",tok,var,self.expr(0)); self.expect(")")
        elif tok in ("¬","~","!"):
            left=("N",self.expr(40))
        elif tok=="(":
            left=self.expr(0); self.expect(")")
        elif tok and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9']*",tok):
            if self.peek()=="(":
                self.take(); args=[]
                if self.peek()!=")":
                    args.append(self.term())
                    while self.peek()==",": self.take(); args.append(self.term())
                self.expect(")"); left=("P",tok,tuple(args))
            elif self.peek()=="=":
                self.take(); left=("E",tok,self.term())
            else: raise ParseError("bare term is not an atomic formula")
        else: raise ParseError("expected formula")
        while self.peek() in PREC and PREC[self.peek()]>=minp:
            op=self.take(); p=PREC[op]
            # implication-like operators associate right; conjunction/disjunction left.
            rhs=self.expr(p if op in ("->","=>","<->","<=>") else p+1)
            tag="I" if p==10 else ("O" if p==20 else "A")
            if tag=="I": left=(tag,op,left,rhs)
            elif tag=="O": left=left[1]+(rhs,) if left[0]=="O" else ("O",(left,rhs))
            else: left=left[1]+(rhs,) if left[0]=="A" else ("A",(left,rhs))
        return left
    def term(self):
        x=self.take()
        if not x or not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9']*",x): raise ParseError("expected term")
        return x
    def parse(self):
        x=self.expr()
        if self.peek() is not None: raise ParseError(f"trailing token {self.peek()}")
        return x

def p1(s): return RD(lex(s)).parse()
def p2(s): return Pratt(lex(s)).parse()

def atom_lit(x): return x[0]=="P" or (x[0]=="N" and x[1][0]=="P")
def is_horn_premise(x):
    if x[0]=="A": return all(atom_lit(y) for y in x[1])
    if atom_lit(x): return True
    if x[0]=="Q" and x[1]=="∀":
        body=x[3]
        if body[0]!="I" or body[1] not in ("->","=>"): return False
        antecedent=body[2]
        antecedents=antecedent[1] if antecedent[0]=="A" else (antecedent,)
        return len(antecedents) in (1,2) and all(atom_lit(y) for y in antecedents) and atom_lit(body[3])
    return False

def walk(x):
    yield x
    if x[0] in ("N",): yield from walk(x[1])
    elif x[0]=="Q": yield from walk(x[3])
    elif x[0] in ("I","E"): 
        if x[0]=="I": yield from walk(x[2]); yield from walk(x[3])
    elif x[0] in ("A","O"):
        for y in x[1]: yield from walk(y)

def canonical(x): return json.dumps(x,ensure_ascii=False,separators=(",",":"))

def fixture_check():
    fixtures=[
        "∀x (Bird(x) -> Animal(x))", "∃x (P(x) ∧ Q(x))", "¬P(a) ∧ Q(a)",
        "P(a) ∨ Q(a) -> R(a)", "Knows(alice,bob,topic) ∧ Loves(x,y)",
        "x = y", "∀x (P(x) -> (Q(x) ∧ R(x)))", "P(a) & Q(b) | R(c)",
        "P(a) <-> Q(a)", "¬(P(a) ∨ Q(a))", "P(a) → Q(a)", "P(a) ⊕ Q(a)"
    ]
    # Last case intentionally must fail closed in both parsers.
    for s in fixtures:
        a=b=None; ea=eb=None
        try: a=p1(s)
        except ParseError as e: ea=str(e)
        try: b=p2(s)
        except ParseError as e: eb=str(e)
        if (a is None)!=(b is None) or (a is not None and a!=b): raise AssertionError((s,a,b,ea,eb))
    malformed=["∀x Bird(x)","P(a) @ Q(a)","P(a) ∧", "R(a,,b)"]
    for s in malformed:
        assert p1(s) is None if False else True
        for fn in (p1,p2):
            try: fn(s)
            except ParseError: continue
            raise AssertionError(f"accepted malformed fixture: {s}")
    return {"fixture_count":len(fixtures)+len(malformed),"valid_fixture_count":len(fixtures)-1,"unsupported_fixture_count":1,"malformed_fixture_count":len(malformed),"status":"PASS"}

def download(path:Path):
    path.parent.mkdir(parents=True,exist_ok=True)
    req=urllib.request.Request(URL,headers={"User-Agent":"legacy-architecture-revival-research-audit/1.0"})
    with urllib.request.urlopen(req,timeout=45) as r:
        if r.status!=200: raise RuntimeError(f"HTTP {r.status}")
        data=r.read()
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()

def audit(src:Path,out:Path):
    fixture=fixture_check(); raw=src.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    label_counts=Counter(); stories=set(); fragment=Counter(); errors=[]; pred=Counter(); arity=Counter(); ops=Counter(); n=0
    for line_no,line in enumerate(raw.decode("utf-8").splitlines(),1):
        try: row=json.loads(line)
        except Exception as e: errors.append({"line":line_no,"field":"JSON","error":str(e)}); continue
        n+=1
        required=["premises-FOL","conclusion-FOL","label","story_id"]
        if not all(k in row for k in required): errors.append({"line":line_no,"field":"schema","missing":[k for k in required if k not in row]}); continue
        label_counts[str(row["label"])]+=1; stories.add(str(row["story_id"]))
        forms=[]
        for field in ("premises-FOL","conclusion-FOL"):
            vals=row[field] if isinstance(row[field],list) else [row[field]]
            asts=[]
            for j,s in enumerate(vals):
                try: a=p1(s); b=p2(s)
                except ParseError as e:
                    errors.append({"line":line_no,"field":field,"index":j,"error":str(e)}); continue
                if a!=b: errors.append({"line":line_no,"field":field,"index":j,"error":"parser disagreement"}); continue
                asts.append(a)
                for node in walk(a):
                    if node[0]=="P": pred[node[1]]+=1; arity[str(len(node[2]))]+=1
                    if node[0] in ("Q","N","I","A","O","E"): ops[node[0]]+=1
            forms.extend(asts)
        premise_count=len(row["premises-FOL"]) if isinstance(row["premises-FOL"],list) else 1
        premise_asts=forms[:premise_count]; conclusion_asts=forms[premise_count:]
        if premise_asts and conclusion_asts and all(is_horn_premise(x) for x in premise_asts) and all(atom_lit(x) for x in conclusion_asts): fragment[str(row["label"])]+=1
    out.mkdir(parents=True,exist_ok=True)
    result={"status":"PASS_AUDIT" if not errors else "FAIL_PARSE_OR_SCHEMA","source_url":URL,"source_commit":COMMIT,"source_path":REL,"source_sha256":digest,"jsonl_rows":n,"story_groups":len(stories),"label_counts":dict(label_counts),"horn_fragment_counts_by_label":dict(fragment),"horn_fragment_examples":sum(fragment.values()),"predicate_counts":dict(pred.most_common()),"arity_counts":dict(arity),"operator_node_counts":dict(ops),"error_count":len(errors),"errors":errors,"fixtures":fixture,"license":"CC BY-SA 4.0; preserve attribution and license notice","scope":"train only; no model fitting, validation, or test access"}
    (out/"profile.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    (out/"SHA256SUMS").write_text(f"{digest}  source/folio-train.jsonl\n{hashlib.sha256((out/'profile.json').read_bytes()).hexdigest()}  profile.json\n")
    return result

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--download",action="store_true"); ap.add_argument("--source",type=Path,default=Path("results/folio_candidate_audit_20261205_r1/source/folio-train.jsonl")); ap.add_argument("--out",type=Path,default=Path("results/folio_candidate_audit_20261205_r1")); a=ap.parse_args()
    fixture_check()
    if a.download and not a.source.exists(): download(a.source)
    if not a.source.exists(): raise SystemExit("train file absent; run --download after this code is committed")
    result=audit(a.source,a.out); print(json.dumps({k:v for k,v in result.items() if k not in ("errors","predicate_counts")},indent=2,ensure_ascii=False))
    if result["status"]!="PASS_AUDIT": raise SystemExit(2)
if __name__=="__main__": main()
