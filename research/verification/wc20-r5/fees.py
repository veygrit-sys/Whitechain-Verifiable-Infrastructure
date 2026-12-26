from verify import read
print('import Cache\nopen WC5')
print('theorem receipts :')
print(' ∧\n'.join(f'  fee {g} {p} {l} = {t}' for n,i,g,p,l,t in read('fees')))
print('  := by decide\n#print axioms receipts')
