
// call site
// move return assigment value into parameter list
@ r1 @
identifier fn;
expression ret;
@@

- ret =
  fn(
+ ret,
  ...);

// update call method
// cal by value -> cal by ref
@ r2 @
identifier r1.fn;
expression e;
@@

  fn (...,
- e
+ &e
  ,...);


// typechecking 
// - fix types
@ f1 @
identifier r1.fn;
type T;
identifier x;
@@

  fn(...,
- T x
+ T *x
  ,...)
  {
  ...
  }

// declar and initialize to sane value
@ new @
identifier r1.fn;
type f1.T;
fresh identifier newx="foo_";
@@

  fn(...)
  {
+ T newx=0;
  ...
  }

// replace if left side of expression
// then replace all left references
@ new2 @
identifier f1.x;
identifier new.newx;
expression E;
@@

(
- x = E
+ newx = E
|
 <+...
- x
+ newx
 ...+>
)

// fix right side dereferencing 
@ new3 @
identifier f1.x;
identifier r1.fn;
@@

 <+...
- x
+ *x
 ...+>

// definition site 
// - fix return value
// - fix return method
@proto@
type T;
identifier r1.fn;
expression E1;
fresh identifier ret="foo_";
@@

- T 
+ void
  fn(
+ T *ret,
  ...)
  { 
  ...
- return E1;
+ *ret = E1;
  }
