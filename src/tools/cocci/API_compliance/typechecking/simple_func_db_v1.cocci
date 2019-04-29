virtual report
virtual org

@initialize:python@
@@
import sys
import sqlalchemy
sys.stderr.write("\n".join( ("Using SQLAlchemy version:",
                             sqlalchemy.__version__) ))
sys.stderr.write("\n")
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import sessionmaker
engine = create_engine("sqlite:///:memory:", echo=False)
base = declarative_base()

class function(base):
   __tablename__ = "numbers"
   name = Column(String, primary_key=True)
   source_file = Column(String, primary_key=True)
   line = Column(Integer, primary_key=True)
   column = Column(Integer, primary_key=True)
   signature = Column(String, primary_key=True)
   ret = Column(String)
   
   def __repr__(self):
      return """<function(name='%s',
source_file='%s',
line='%s',
column='%s',
signature='%s',
ret='%s')>""" % (self.name,
                 self.source_file,
                 self.line,
                 self.column,
                 self.signature,
                 self.ret)

configured_session = sessionmaker(bind=engine)
session = configured_session()
base.metadata.create_all(engine)

def store_number(fun, source, sig, ret):
    """Add an integer to an internal table."""
    for place in source:
       entry = function(name = fun,
                        source_file = place.file,
                        line = place.line,
                        column = int(place.column) + 1,
                        signature = sig,
                        ret = ret)
       session.add(entry)

@match1@
type T1,T2;
idexpression T1 call;
idexpression T2 ret;
identifier f;
position p0,p1;
@@

f@p0(...) {
<+...
* ret = call@p1(...)
...+>
}

@match2@
type T1;
idexpression T1 call;
identifier f;
position p0,p1;
@@

f@p0(...) {
<+...
* call@p1(...);
...+>
}

@script:python store1_org depends on match1@
p0 << match1.p0;
p1 << match1.p1;
fn << match1.f;
call << match1.call;
T1 << match1.T1;
T2 << match1.T2;
@@                                                                              
store_number(call, p1, T1, T2)
session.commit()

@script:python store2_org depends on match2@
p0 << match2.p0;
p1 << match2.p1;
fn << match2.f;
call << match2.call;
T1 << match2.T1;
@@                                                                              
store_number(call, p1, T1, "NA")
session.commit()

@finalize:python@
@@
for entries in session.query(function):
   print(entries)
