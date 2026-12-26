from finalbench import *
import random
def shuffled():
 rows=[dump(row(x)) for rs in sources().values() for x in rs]
 random.Random(1875).shuffle(rows)
 assert len(set(rows))==len(rows)==540
 return rows
if __name__=='__main__':test('shuffled',shuffled(),540,6)
