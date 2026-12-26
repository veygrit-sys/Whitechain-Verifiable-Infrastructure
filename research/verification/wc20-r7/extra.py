from shuffle import *
cmd[0]='r7/fast/target/release/native'
if __name__=='__main__':
 import faults;sys.stdout.flush()
 for name,rs in sources().items():
  rows=[dump(row(r)) for r in rs]
  for n in (40,1000):test(name,rows,n,6)
 test('shuffled',shuffled(),540,6)
