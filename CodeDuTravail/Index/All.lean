import CodeDuTravail.Kernel
import CodeDuTravail.Index.Future
import CodeDuTravail.Index.Live00
import CodeDuTravail.Index.Live01
import CodeDuTravail.Index.Live02
import CodeDuTravail.Index.Live03
import CodeDuTravail.Index.Live04
import CodeDuTravail.Index.Live05
import CodeDuTravail.Index.Live06
import CodeDuTravail.Index.Live07
import CodeDuTravail.Index.Live08
import CodeDuTravail.Index.Live09
import CodeDuTravail.Index.Live10
import CodeDuTravail.Index.Live11
import CodeDuTravail.Index.Live12
import CodeDuTravail.Index.Live13
import CodeDuTravail.Index.Live14
import CodeDuTravail.Index.Live15
import CodeDuTravail.Index.Inact00
import CodeDuTravail.Index.Inact01
import CodeDuTravail.Index.Inact02
import CodeDuTravail.Index.Inact03
import CodeDuTravail.Index.Inact04
import CodeDuTravail.Index.Inact05
import CodeDuTravail.Index.Inact06
import CodeDuTravail.Index.Inact07
import CodeDuTravail.Index.Inact08
import CodeDuTravail.Index.Inact09
import CodeDuTravail.Index.Inact10
import CodeDuTravail.Index.Inact11
import CodeDuTravail.Index.Inact12
import CodeDuTravail.Index.Inact13
import CodeDuTravail.Index.Inact14
import CodeDuTravail.Index.Inact15
import CodeDuTravail.Index.Other00
import CodeDuTravail.Index.Other01
import CodeDuTravail.Index.Other02
import CodeDuTravail.Index.Other03
import CodeDuTravail.Index.Other04
import CodeDuTravail.Index.Other05
import CodeDuTravail.Index.Other06
import CodeDuTravail.Index.Other07
import CodeDuTravail.Index.Other08
import CodeDuTravail.Index.Other09
import CodeDuTravail.Index.Other10
import CodeDuTravail.Index.Other11
import CodeDuTravail.Index.Other12
import CodeDuTravail.Index.Other13
import CodeDuTravail.Index.Other14
import CodeDuTravail.Index.Other15
import CodeDuTravail.Index.Compact00
import CodeDuTravail.Index.Compact01
import CodeDuTravail.Index.Compact02
import CodeDuTravail.Index.Compact03
import CodeDuTravail.Index.Compact04
import CodeDuTravail.Index.Compact05
import CodeDuTravail.Index.Compact06
import CodeDuTravail.Index.Compact07
import CodeDuTravail.Index.Compact08
import CodeDuTravail.Index.Compact09
import CodeDuTravail.Index.Compact10
import CodeDuTravail.Index.Compact11
import CodeDuTravail.Index.Compact12
import CodeDuTravail.Index.Compact13
import CodeDuTravail.Index.Compact14
import CodeDuTravail.Index.Compact15

namespace CodeDuTravail.Index

def liveIdx : Bucket256 := {
  b0 := liveGroup00
  b1 := liveGroup01
  b2 := liveGroup02
  b3 := liveGroup03
  b4 := liveGroup04
  b5 := liveGroup05
  b6 := liveGroup06
  b7 := liveGroup07
  b8 := liveGroup08
  b9 := liveGroup09
  b10 := liveGroup10
  b11 := liveGroup11
  b12 := liveGroup12
  b13 := liveGroup13
  b14 := liveGroup14
  b15 := liveGroup15
}

def inactiveIdx : Bucket256 := {
  b0 := inactGroup00
  b1 := inactGroup01
  b2 := inactGroup02
  b3 := inactGroup03
  b4 := inactGroup04
  b5 := inactGroup05
  b6 := inactGroup06
  b7 := inactGroup07
  b8 := inactGroup08
  b9 := inactGroup09
  b10 := inactGroup10
  b11 := inactGroup11
  b12 := inactGroup12
  b13 := inactGroup13
  b14 := inactGroup14
  b15 := inactGroup15
}

def otherLiveIdx : Bucket256 := {
  b0 := otherGroup00
  b1 := otherGroup01
  b2 := otherGroup02
  b3 := otherGroup03
  b4 := otherGroup04
  b5 := otherGroup05
  b6 := otherGroup06
  b7 := otherGroup07
  b8 := otherGroup08
  b9 := otherGroup09
  b10 := otherGroup10
  b11 := otherGroup11
  b12 := otherGroup12
  b13 := otherGroup13
  b14 := otherGroup14
  b15 := otherGroup15
}

def compactLiveIdx : Bucket256 := {
  b0 := compactGroup00
  b1 := compactGroup01
  b2 := compactGroup02
  b3 := compactGroup03
  b4 := compactGroup04
  b5 := compactGroup05
  b6 := compactGroup06
  b7 := compactGroup07
  b8 := compactGroup08
  b9 := compactGroup09
  b10 := compactGroup10
  b11 := compactGroup11
  b12 := compactGroup12
  b13 := compactGroup13
  b14 := compactGroup14
  b15 := compactGroup15
}

theorem liveIdx_valid : liveIdx.Valid :=
  Bucket256.valid_of_groups liveIdx liveGroup00_valid liveGroup01_valid liveGroup02_valid liveGroup03_valid liveGroup04_valid liveGroup05_valid liveGroup06_valid liveGroup07_valid liveGroup08_valid liveGroup09_valid liveGroup10_valid liveGroup11_valid liveGroup12_valid liveGroup13_valid liveGroup14_valid liveGroup15_valid

theorem inactiveIdx_valid : inactiveIdx.Valid :=
  Bucket256.valid_of_groups inactiveIdx inactGroup00_valid inactGroup01_valid inactGroup02_valid inactGroup03_valid inactGroup04_valid inactGroup05_valid inactGroup06_valid inactGroup07_valid inactGroup08_valid inactGroup09_valid inactGroup10_valid inactGroup11_valid inactGroup12_valid inactGroup13_valid inactGroup14_valid inactGroup15_valid

theorem otherLiveIdx_valid : otherLiveIdx.Valid :=
  Bucket256.valid_of_groups otherLiveIdx otherGroup00_valid otherGroup01_valid otherGroup02_valid otherGroup03_valid otherGroup04_valid otherGroup05_valid otherGroup06_valid otherGroup07_valid otherGroup08_valid otherGroup09_valid otherGroup10_valid otherGroup11_valid otherGroup12_valid otherGroup13_valid otherGroup14_valid otherGroup15_valid

theorem compactLiveIdx_valid : compactLiveIdx.Valid :=
  Bucket256.valid_of_groups compactLiveIdx compactGroup00_valid compactGroup01_valid compactGroup02_valid compactGroup03_valid compactGroup04_valid compactGroup05_valid compactGroup06_valid compactGroup07_valid compactGroup08_valid compactGroup09_valid compactGroup10_valid compactGroup11_valid compactGroup12_valid compactGroup13_valid compactGroup14_valid compactGroup15_valid

theorem liveIdx_size : liveIdx.size = 151030 := by
  simp [Bucket256.size, liveIdx, liveGroup00_size, liveGroup01_size, liveGroup02_size, liveGroup03_size, liveGroup04_size, liveGroup05_size, liveGroup06_size, liveGroup07_size, liveGroup08_size, liveGroup09_size, liveGroup10_size, liveGroup11_size, liveGroup12_size, liveGroup13_size, liveGroup14_size, liveGroup15_size]

theorem liveIdx_countCode0 : liveIdx.countCode0 = 11599 := by
  simp [Bucket256.countCode0, liveIdx, liveGroup00_countCode0, liveGroup01_countCode0, liveGroup02_countCode0, liveGroup03_countCode0, liveGroup04_countCode0, liveGroup05_countCode0, liveGroup06_countCode0, liveGroup07_countCode0, liveGroup08_countCode0, liveGroup09_countCode0, liveGroup10_countCode0, liveGroup11_countCode0, liveGroup12_countCode0, liveGroup13_countCode0, liveGroup14_countCode0, liveGroup15_countCode0]

theorem inactiveIdx_size : inactiveIdx.size = 67534 := by
  simp [Bucket256.size, inactiveIdx, inactGroup00_size, inactGroup01_size, inactGroup02_size, inactGroup03_size, inactGroup04_size, inactGroup05_size, inactGroup06_size, inactGroup07_size, inactGroup08_size, inactGroup09_size, inactGroup10_size, inactGroup11_size, inactGroup12_size, inactGroup13_size, inactGroup14_size, inactGroup15_size]

theorem otherLiveIdx_size : otherLiveIdx.size = 99857 := by
  simp [Bucket256.size, otherLiveIdx, otherGroup00_size, otherGroup01_size, otherGroup02_size, otherGroup03_size, otherGroup04_size, otherGroup05_size, otherGroup06_size, otherGroup07_size, otherGroup08_size, otherGroup09_size, otherGroup10_size, otherGroup11_size, otherGroup12_size, otherGroup13_size, otherGroup14_size, otherGroup15_size]

theorem compactLiveIdx_size : compactLiveIdx.size = 149319 := by
  simp [Bucket256.size, compactLiveIdx, compactGroup00_size, compactGroup01_size, compactGroup02_size, compactGroup03_size, compactGroup04_size, compactGroup05_size, compactGroup06_size, compactGroup07_size, compactGroup08_size, compactGroup09_size, compactGroup10_size, compactGroup11_size, compactGroup12_size, compactGroup13_size, compactGroup14_size, compactGroup15_size]

end CodeDuTravail.Index
