from data import load
print('import Batch\nopen WC6')
for i in range(10):
 print('def xs%d : List Row := ['%i,','.join('⟨%d,%d,%d,%d⟩'%tuple(row[2:]) for row in load('charges')[100*i:100*(i+1)]),']')
 print(f'theorem verify{i} : xs{i}.all ok = true := by decide\n#print axioms verify{i}')
