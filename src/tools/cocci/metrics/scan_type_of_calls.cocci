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
   parameter_number = Column(Integer)
   rtype = Column(String)
   
   def __repr__(self):
      return """<function(name='%s',
source_file='%s',
line='%s',
column='%s',
parameter_number='%s',
rtype='%s')>""" % (self.name,
                   self.source_file,
                   self.line,
                   self.column,
                   self.parameter_number,
                   self.rtype)

configured_session = sessionmaker(bind=engine)
session = configured_session()
base.metadata.create_all(engine)

def store_number(fun, source, count, rtype):
    """Add an integer to an internal table."""
    for place in source:
       entry = function(name = fun,
                        source_file = place.file,
                        line = place.line,
                        column = int(place.column) + 1,
                        parameter_number = count,
			rtype = rtype)
       session.add(entry)

@counting_parameters@
identifier call;
parameter list[number] pl;
position pos;
type T;
@@
 {
  <...
  T call@pos(pl);
  ...>
 }

@script:python collection@
fun << counting_parameters.call;
count << counting_parameters.number;
place << counting_parameters.pos;
rtype << counting_parameters.T;
@@
store_number(fun, place, count, rtype)

@finalize:python@
@@
session.commit()
for entry in session.query(function).filter(function.parameter_number >= 8):
   print(entry)                                                                 
