"""Offline predicates on normalized inputs. No authority to transact or disclose."""
def natural(*xs):
    if any(type(x) is not int or x<0 for x in xs): raise ValueError("natural required")
def flags(*xs):
    if any(type(x) is not bool for x in xs): raise ValueError("boolean required")
def soul(verified,member,revoked):
    flags(verified,member,revoked)
    return verified and member and not revoked
def afford(balance,amount,gas,price,l1):
    natural(balance,amount,gas,price,l1)
    return amount+gas*price+l1<=balance
def behind(observed,anchor):
    natural(observed,anchor)
    return anchor<observed  # False does not establish finality
def reconcile(due,settled):
    """One invoice and asset. Caller binds, authenticates and deduplicates credits."""
    settled=tuple(settled)
    natural(due,*settled)
    delta=due-sum(settled)
    return max(delta,0),max(-delta,0)
def ship(ok,consent,purpose,issued_version,current,now,expiry):
    flags(ok,consent,purpose)
    natural(issued_version,current,now,expiry)
    return ok and consent and purpose and issued_version==current and now<expiry
def lookup(rows,requests,indexed=True):
    """Normalized (network,height,root,address) keys and integer balances."""
    if indexed:
        d=dict(rows)
        if len(d)!=len(rows): raise ValueError("duplicate")
        return [d.get(k) for k in requests]
    if len(set(k for k,v in rows))!=len(rows): raise ValueError("duplicate")
    result=[]
    for k in requests:
        for key,v in rows:
            if key==k:
                result.append(v)
                break
        else:
            result.append(None)
    return result
