import struct
R_MIPS_26=4
ZERO,AT,V0,V1,A0,A1,A2,A3,T0,T1,T2,T3,T4,T5,T6,T7,S0,S1,S2,S3,S4,S5,S6,S7,T8,T9,K0,K1,GP,SP,FP,RA=range(32)
def I(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def R(rs,rt,rd,sh,fn):return rs<<21|rt<<16|rd<<11|sh<<6|fn
def J(op,target):return op<<26|((target>>2)&0x3ffffff)
def addiu(rt,rs,n):return I(9,rs,rt,n)
def lui(rt,n):return I(15,0,rt,n)
def sw(rt,off,rs):return I(43,rs,rt,off)
def lw(rt,off,rs):return I(35,rs,rt,off)
def beq(rs,rt,n):return I(4,rs,rt,n)
def bne(rs,rt,n):return I(5,rs,rt,n)
def addu(rd,rs,rt):return R(rs,rt,rd,0,0x21)
def jr(rs):return R(rs,0,0,0,8)
def move(rd,rs):return addu(rd,rs,0)
def jal(t):return J(3,t)
def nop():return 0
class Asm:
 def __init__(self,base):self.base=base;self.words=[];self.relocs=[];self.labels={};self.fixes=[]
 @property
 def pc(self):return self.base+len(self.words)*4
 def emit(self,w):self.words.append(w)
 def label(self,n):self.labels[n]=len(self.words)
 def branch(self,kind,rs,rt,label):self.fixes.append((len(self.words),kind,rs,rt,label));self.emit(0)
 def load_imm(self,r,n):
  if -32768<=n<=32767:self.emit(addiu(r,0,n))
  else:self.emit(lui(r,(n>>16)&65535));self.emit(I(13,r,r,n))
 def call(self,t,delay=0):self.relocs.append((self.pc,4));self.emit(jal(t));self.emit(delay)
 def finish(self):
  for p,k,rs,rt,l in self.fixes:self.words[p]=I(4 if k=='beq' else 5,rs,rt,self.labels[l]-p-1)
  return b''.join(struct.pack('<I',w) for w in self.words),self.relocs
