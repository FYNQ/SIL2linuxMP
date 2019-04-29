@initialize:python@
@@
import sys
import re
import sqlalchemy
sys.stderr.write("\n".join( ("Using SQLAlchemy version:",
                             sqlalchemy.__version__) ))
sys.stderr.write("\n")
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import sessionmaker

# ugly brute force equivalence dictionary
b,c,uc,s,us,i,u,l,ul,ll,ull,ptr = 'bool','char','uchar','short','ushort','int','uint', 'long','ulong','longlong','ulonglong','ptr' ;

s_types = ('char','short','int','long','longlong')
u_types = ('enum','bool','uchar','ushort','uint','ulong','ulonglong')

types_equiv = {'bool':b,'_Bool':b,
               'signed char':c, '__signed__ char':c, '__s8':c, 
               's8':c, 'int8_t':c,
               'unsigned char':uc, 'u_char':uc, '__u8':uc, 
               'u8':uc, 'unchar':uc,  'u_int8_t':uc, 'uint8_t':uc,
               'signed short':s, '__signed__ short':s, 's16':s, 'int16_t':s,
               'unsigned short':us, '__u16':us, 'u16':us, 'u_short':us,
               'ushort':us, 'u_int16_t':us, 'uint16_t':us,
               '__signed__ int':i, 'int32_t':i,  's_int32_t':i,
               'int':i,'signed int':i, 's32':i,'__s32':i,'int __sched':i,
               'u32':u,'unsigned int':u,'uint':u, '__u32':u, 'unsigned':u, 
               'u_int32_t':u, 'uInt':u, 'u_int':u, 'uint':u, 'uint32_t':u,
               'long':l,'signed long':l, '__kernel_long_t':l,'ssize_t':l,
               '__kernel_ulong_t':ul,'u_long':ul, 'ulong':ul,'size_t':ul,
               'unsigned long':ul,
               'signed long long':ll, '__signed__ long long':ll, '__s64':ll,
               's64':ll,'int64_t':ll,'long long':ll,
               'u64':ull,'__u64':ull,'uint64_t':ull,'u_int64_t':ull,
               'unsigned long long':ull,
               'char *':ptr,'void *':ptr};
engine = create_engine("sqlite:///:memory:", echo=False)
base = declarative_base()

class function(base):
   __tablename__ = "numbers"
   name = Column(String, primary_key=True)
   source_file = Column(String, primary_key=True)
   line = Column(Integer, primary_key=True)
   column = Column(Integer, primary_key=True)
   ftype = Column(String)
   rtype = Column(String)
   
   def __repr__(self):
      return """<function(name='%s',
source_file='%s',
line='%s',
column='%s',
ftype='%s',
rtype='%s')>""" % (self.name,
                   self.source_file,
                   self.line,
                   self.column,
                   self.ftype,
                   self.rtype)

configured_session = sessionmaker(bind=engine)
session = configured_session()
base.metadata.create_all(engine)

def store_number(fun, source, f, r):
    """Add an integer to an internal table."""
    for place in source:
       entry = function(name = fun,
                        source_file = place.file,
                        line = place.line,
                        column = int(place.column) + 1,
                        ftype = f,
			rtype = r)
       session.add(entry)

@counting_parameters exists@
type T1,T2;
idexpression T1 ok;
idexpression T2 ret;
identifier f;
constant C;
position p;
@@

T1 f(...) {
<+...
(
return ok;
|
return C;
|
return@p ret;
)
...+>
}


@script:python collection@
fun << counting_parameters.f;
place << counting_parameters.p;
ftype << counting_parameters.T1;
rtype << counting_parameters.T2;
@@
store_number(fun, place, ftype, rtype)

@finalize:python@
@@
session.commit()
for entry in session.query(function):
   if types_equiv.has_key(entry.ftype) and types_equiv.has_key(entry.rtype):
      f = types_equiv[entry.ftype]
      r = types_equiv[entry.rtype]
      if f != r:
          if ((r in s_types) and (f in u_types)) or ((r in u_types) and (f in s_types)):
             print "===========sign mismatch===========";
             print (entry);
             print "===================================";
          else:
             print (entry);
   else:
      print "--------unknown type found---------";
      print (entry);
      print "-----------------------------------";
