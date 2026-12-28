import Threshold
open Nova.R05 Nova.Bins
#check Nova.R05.taylorA
#check Nova.R05.taylorB
#check Nova.R05.taylorC
#check Nova.R05.taylorD
#check Nova.R05.cover
#check Nova.R05.exceptions
#check Nova.R05.noDecoder
#check Nova.R05.decode_eq
#check Nova.R05.first42
#print axioms Nova.R05.first42
#print axioms Nova.R05.decode_eq

-- A deliberately non-unique list. On the shared endpoint the first row wins.
example : decode [⟨1,10,11⟩, ⟨2,11,12⟩] 11 = 1 := by decide +kernel
example : decode [⟨1,10,11⟩, ⟨2,11,12⟩] 12 = 2 := by decide +kernel
example : decode [⟨1,10,11⟩, ⟨2,11,12⟩] 13 = 0 := by decide +kernel
-- Runtime illustrations separate from the formal results.
#eval [2214706907754, 2214706907755, 2214706860235, 2214706860237,
       2214705993255, 2214705993256, 0, 2214706939440].map (decode table42)
