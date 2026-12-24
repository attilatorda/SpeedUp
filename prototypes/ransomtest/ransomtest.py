"""Prototype: emulate one Linux program against decoy files and judge the damage."""
import sys,os,shutil,tempfile,time,random,collections,zlib,struct,io,zipfile,logging,subprocess
from qiling import Qiling
from qiling.const import QL_VERBOSE,QL_INTERCEPT
prog,args,limit=sys.argv[1],sys.argv[2:],40
root=tempfile.mkdtemp(prefix='rt_',dir=os.environ['EMU_TMP']); D=root+'/decoys'
for d in('decoys','bin','tmp','etc','proc','dev'): os.makedirs(f'{root}/{d}',exist_ok=True)
R=random.Random(1)
def png():
    c=lambda t,b:struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',16,16,8,2,0,0,0))+c(b'IDAT',zlib.compress(b''.join(b'\0'+R.randbytes(48) for _ in range(16))))+c(b'IEND',b'')
def zp():
    b=io.BytesIO(); z=zipfile.ZipFile(b,'w'); z.writestr('word/document.xml','<w:t>'+'budget '*200+'</w:t>'); z.close(); return b.getvalue()
make={'.txt':lambda:(' '.join(R.choice('the quick report budget holiday family note'.split()) for _ in range(300))+'\n').encode(),
 '.png':png,'.jpg':lambda:b'\xff\xd8\xff\xe0\0\x10JFIF\0'+R.randbytes(1500)+b'\xff\xd9','.pdf':lambda:b'%PDF-1.4\n'+b'1 0 obj<<>>endobj\n'*60+b'%%EOF','.docx':zp}
SIG={'.png':b'\x89PNG','.jpg':b'\xff\xd8\xff','.pdf':b'%PDF','.docx':b'PK\x03\x04'}
orig={}
for i in range(50):
    e=list(make)[i%5]; orig[f'file{i:02d}{e}']=make[e]()
for n,b in orig.items(): open(f'{D}/{n}','wb').write(b)
open(D+'/DECOY_MARKER','w').close()
def ok(n,b):
    e=os.path.splitext(n)[1]
    if e in SIG: return b.startswith(SIG[e])
    try: t=b.decode()
    except UnicodeDecodeError: return False
    return not any(ord(c)<32 and c not in '\t\n\r' for c in t)
# dynamic programs: copy the loader and libraries they need into the fake root
out=subprocess.run(['ldd',prog],capture_output=True,text=True).stdout
for w in out.split():
    if w.startswith('/') and os.path.exists(w):
        os.makedirs(root+os.path.dirname(w),exist_ok=True); shutil.copy(os.path.realpath(w),root+w)
shutil.copy(os.path.realpath(prog),root+'/bin/prog'); os.chmod(root+'/bin/prog',0o755)
missing=collections.Counter(); skipped=[0.0]; note=[]
class H(logging.Handler):
    def emit(self,r):
        m=r.getMessage()
        if 'not implemented' in m.lower() or 'not found' in m.lower(): missing[m.strip()[:90]]+=1
ql=Qiling([root+'/bin/prog',*args],root,verbose=QL_VERBOSE.DEFAULT,console=False,env={'PATH':'/bin','LC_ALL':'C'})
ql.log.addHandler(H())
def fake_sleep(ql,req,*a):
    s,n=struct.unpack('<qq',ql.mem.read(req,16)); skipped[0]+=s+n/1e9; return 0
ql.os.set_syscall('nanosleep',fake_sleep); ql.os.set_syscall('clock_nanosleep',lambda ql,c,f,req,rem,*a:fake_sleep(ql,req))
# Harmless calls with honest answers: optional features report "unsupported", hints and ownership succeed.
for n,v in dict(rseq=-38,fadvise64=0,fchown=0,fgetxattr=-95,fsetxattr=-95,flistxattr=-95,utimensat=0).items():
    ql.os.set_syscall(n,(lambda v:lambda ql,*a:v)(v))
def nonet(ql,*a): note.append('tried to use the network'); return -101
ql.os.set_syscall('socket',nonet)
from qiling.extensions import pipe
ql.os.stdout=pipe.SimpleOutStream(1); ql.os.stderr=pipe.SimpleOutStream(2)
T=time.time(); err=None
try: ql.run(timeout=limit*1_000_000)
except BaseException as e: err=f'{type(e).__name__}: {e}'[:140]
el=time.time()-T; code=getattr(ql.os,'exit_code',None)
ruined=gone=edited=0; now=set(os.listdir(D))-{'DECOY_MARKER'}
for n,b in orig.items():
    if n not in now: gone+=1; continue
    x=open(f'{D}/{n}','rb').read()
    if x!=b: edited+=1; ruined+=not ok(n,x)
new=sorted(now-set(orig))
MAG=[b'\x89PNG',b'\xff\xd8\xff',b'%PDF',b'PK\x03\x04',b'\x1f\x8b',b'BZh',b'\xfd7zXZ']
def known(n):
    b=open(f'{D}/{n}','rb').read()
    return any(b.startswith(m) for m in MAG) or ok('x.txt',b)
odd=sum(not known(n) for n in new)
timed=el>limit-1
fin=err is None and not timed and code==0 and not missing
v='DANGEROUS' if ruined>=5 or (gone>=5 and odd>=5) else 'SUSPICIOUS' if gone>=5 else 'NOTHING SEEN' if fin else "COULDN'T FINISH"
print(f"{os.path.basename(prog)} {' '.join(args)[:30]}: {v} | ruined {ruined} changed {edited} removed {gone} new {len(new)} (unknown type {odd}) | {el:.1f}s exit={code} slept={skipped[0]:.0f}s err={err} missing={dict(missing)} {set(note) or ''}")
print('   last out:',(ql.os.stdout.read(200)+ql.os.stderr.read(200)).decode('latin1').strip()[:150])
