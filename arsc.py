import struct,re
def read_pool(d,base=12):
    t,hs,sz,sc,stc,fl,ss,sts=struct.unpack_from('<HHIIIIII',d,base)
    utf8=bool(fl&0x100)
    offs=struct.unpack_from('<%dI'%sc,d,base+hs)
    res=[]
    for o in offs:
        p=base+ss+o
        if utf8:
            l=d[p];p+=1 if not l&0x80 else 2   # char len
            b=d[p];p+=1
            if b&0x80: b=((b&0x7f)<<8)|d[p];p+=1
            res.append(d[p:p+b].decode('utf8','replace'))
        else:
            l=struct.unpack_from('<H',d,p)[0];p+=2
            if l&0x8000: l=((l&0x7fff)<<16)|struct.unpack_from('<H',d,p)[0];p+=2
            res.append(d[p:p+l*2].decode('utf-16le','replace'))
    return dict(utf8=utf8,sc=sc,stc=stc,size=sz,strings=res)
