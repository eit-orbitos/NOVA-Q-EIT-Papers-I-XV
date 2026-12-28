import Quantized

open Nova.Temporal.Quantized
def main : IO Unit := do
  for k in [13, 14, 15, 16] do
    for c in [0:19998] do
      IO.println s!"{k},{c},{readout k c}"
  for i in [0, 1, 2, 4999, 9997, 9998] do
    for b in [0, 1] do
      if decode 15 (readout 15 (2*i+b)) != some (i,b) then
        throw (IO.userError "decode failed")
  if decode 15 32768 != none then throw (IO.userError "unexpected lookup")
