"""New two-per-relation source banks for matched subset tests."""
from pathlib import Path
import sys
import r630
from r630 import gen,r628

blocks = """H is listed as T's father|T is the first child of H
H constitutes a chapter in T|T contains a module called H
H lies inside the city limits of T|T is the city hosting H
H has a day job at T|T is the organization employing H

H is a mother to T|T is the boy whom H fathered
H is a small piece of T|T includes H as an integral element
H can be seen within T|T is the area occupied by H
H works for the firm T|T has hired H for a job

H is the parent of the girl T|T was born to a mother named H
H makes up a section of T|T has a component known as H
H is located in the district of T|T is the region containing H
H is an employee on T's payroll|T employs H in a full time role

H gave birth to daughter T|T has H for a dad
H forms a module within T|T includes H among its parts
H is built within T|T is the place hosting H
H works at T for pay|T is the employer that pays H

H became T's father at birth|T is one of H's children
H is a unit within the structure of T|T incorporates a part named H
H is found in the city of T|T is the location where H stands
H is a full time employee of T|T employs H as a clerk

H is T's mom|T is the baby born to H
H represents a fraction of T|T contains H as a smaller piece
H lies within the perimeter of T|T is where H is housed
H earns a living as an employee of T|T has a paid worker called H

H is recorded as the mother of T|T is H's adopted son
H is a particular component of T|T has a division called H
H stands inside the grounds of T|T is the zone in which H lies
H is contracted as an employee by T|T is the company employing H

H has a son named T|T has H for a mother
H is a chapter contained in T|T contains H as one element
H sits in the district named T|T contains the site of H
H works on staff for T|T pays wages to its employee H

H is the dad who raised T|T was born as H's son
H is included in T as a section|T is composed in part of H
H is situated inside the city T|T is where H has its premises
H is paid a salary by T|T employs H as a supervisor

H is one of the parents of T|T is H's biological daughter
H makes up a single unit of T|T has H as an element
H is inside the borders of T|T is the country where H stands
H is on the staff of company T|T has H as a paid member of staff

H is the father who raised T|T is a child adopted by H
H is an internal module of T|T contains H as an integral section
H is based within the region of T|T is the county containing H
H holds a staff position at T|T is the firm that employs H

H has a daughter named T|T is H's adopted child
H is a piece belonging to T|T is made up partly of H
H is situated in the town of T|T is the district housing H
H has been employed by T|T gives H a salary as its employee"""


def inventories():
    seen = set(r628.r624.keys+r628.r626.keys)
    seen.update(r628.r624.base)
    seen.update(p for ps in r628.novel.values() for p in ps)
    for source in (r628,r630):
        seen.update(k for _,_,g in source.inventories() for k in g)
    for seed,block in enumerate(blocks.split('\n\n'),63201):
        groups = [[p.replace('H','{head}').replace('T','{tail}')+'.' for p in line.split('|')]
                  for line in block.splitlines()]
        gold = {k:i for i,g in enumerate(groups) for k in g}
        assert len(gold)==8 and seen.isdisjoint(gold)
        seen.update(gold)
        yield seed,dict(zip(gen.REL,groups,strict=True)),gold


if __name__=='__main__':
    assert len(list(inventories()))==12
    r628.collect(Path(sys.argv[1]),Path(sys.argv[2]),inventories)
