#!/usr/bin/env python3
import json,re,shlex,sys,unicodedata
from pathlib import Path
R=Path(__file__).resolve().parents[1]
E=re.compile(r"(?<![\w.-])\.env(?:\.[\w-]+)*(?![\w.-])",re.I)
M=re.compile(r"[\x3b\x26\x7c\x3c\x3e\x60\x24\x23\x28\x29\x5c\x0a\x0d]")
def deny():
 print("blocked",file=sys.stderr);sys.exit(2)
def norm(s):
 return "".join(c for c in unicodedata.normalize("NFKC",s).casefold() if unicodedata.category(c)!="Cf").replace("\\","/")
def secret(s):
 return any(m.group()!=".env.example" for m in E.finditer(norm(s)))
def safe(p):
 if not isinstance(p,str) or not p or secret(p):return False
 try:
  p=Path(p);p=(p if p.is_absolute() else R/p).resolve();p.relative_to(R);return not secret(str(p))
 except Exception:return False
try:
 e=json.load(sys.stdin);t=e.get("herramienta","").casefold();a=e.get("entrada",{})
 if not isinstance(a,dict):deny()
except Exception:deny()
if t=="read":
 if safe(a.get("ruta")):sys.exit(0)
 deny()
if t!="bash":deny()
c=a.get("comando",a.get("command",""))
if not isinstance(c,str) or not c.strip() or secret(c) or M.search(c):deny()
try:v=shlex.split(c)
except Exception:deny()
if not v:deny()
x=Path(v[0]).name.casefold()
if re.fullmatch(r"python(?:3(?:\.\d+)?)?|py",x) and v[1:3]==["-m","unittest"]:sys.exit(0)
if x=="ls":
 o={"-a","-l","-la","-al","-lah","--all","--long"}
 if all((a in o) if a.startswith("-") else safe(a) for a in v[1:]):sys.exit(0)
if x=="cat":
 o={"-n","-A","-b","--number","--show-all"}
 if v[1:] and all((a in o) if a.startswith("-") else safe(a) for a in v[1:]):sys.exit(0)
if x=="echo" or (x=="pwd" and len(v)==1):sys.exit(0)
if x=="git" and v[1:2]==["status"]:
 o={"-s","--short","-b","--branch","-sb","--porcelain","--porcelain=v1","--porcelain=v2","--untracked-files=no"}
 if all(a in o for a in v[2:]):sys.exit(0)
if x=="git" and len(v)==4 and v[1:3]==["push","origin"] and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]*",v[3]) and ".." not in v[3]:sys.exit(0)
deny()