import Threshold
open Nova.R05 Nova.Bins
example : decode [⟨1,10,11⟩, ⟨2,11,12⟩] 11 = 2 := by decide +kernel
