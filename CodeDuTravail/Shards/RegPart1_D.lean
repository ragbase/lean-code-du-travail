import CodeDuTravail.Kernel
import CodeDuTravail.Index.All

set_option maxRecDepth 8192
namespace CodeDuTravail.Shards.RegPart1_D
open CodeDuTravail.Index

def allRefs : List Ref := [
  { sourceNum := "R1452-4", sourceId := "LEGIARTI000054560799", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038064, targetCompactKey := 95192642428875056, targetNum := "R1454-10", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1452-4", sourceId := "LEGIARTI000054560799", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038066, targetCompactKey := 95192642428875058, targetNum := "R1454-12", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1452-4", sourceId := "LEGIARTI000054560799", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038072, targetCompactKey := 95192642428875064, targetNum := "R1454-18", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1452-5", sourceId := "LEGIARTI000032580105", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277251889, targetCompactKey := 371846259487281, targetNum := "R1452-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-12", sourceId := "LEGIARTI000032580203", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20198968, targetCompactKey := 20198968, targetNum := "468", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-12", sourceId := "LEGIARTI000032580203", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 21992261378569743667, targetCompactKey := 93503792568611123, targetNum := "L1454-1-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-13", sourceId := "LEGIARTI000045823750", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 21992261378569743667, targetCompactKey := 93503792568611123, targetNum := "L1454-1-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-14", sourceId := "LEGIARTI000049816260", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 85905059135435060, targetCompactKey := 93503783928475956, targetNum := "L1226-14", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-14", sourceId := "LEGIARTI000049816260", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335566670605624, targetCompactKey := 365249156100920, targetNum := "L1243-8", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-14", sourceId := "LEGIARTI000049816260", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 85905071936451378, targetCompactKey := 93503783978480434, targetNum := "L1251-32", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-14", sourceId := "LEGIARTI000049816260", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 339973273365810, targetCompactKey := 365266369392946, targetNum := "L5421-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-14", sourceId := "LEGIARTI000049816260", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85905063396847920, targetCompactKey := 95192633805386032, targetNum := "R1234-10", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-14", sourceId := "LEGIARTI000049816260", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85905063396847922, targetCompactKey := 95192633805386034, targetNum := "R1234-12", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1454-14", sourceId := "LEGIARTI000049816260", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335566653893945, targetCompactKey := 371846225802297, targetNum := "R1234-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-15", sourceId := "LEGIARTI000032580367", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038068, targetCompactKey := 95192642428875060, targetNum := "R1454-14", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-16", sourceId := "LEGIARTI000018536030", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038068, targetCompactKey := 95192642428875060, targetNum := "R1454-14", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-16", sourceId := "LEGIARTI000018536030", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038069, targetCompactKey := 95192642428875061, targetNum := "R1454-15", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-17", sourceId := "LEGIARTI000034742167", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038066, targetCompactKey := 95192642428875058, targetNum := "R1454-12", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-17", sourceId := "LEGIARTI000034742167", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038067, targetCompactKey := 95192642428875059, targetNum := "R1454-13", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-18", sourceId := "LEGIARTI000032580178", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 21992261378569743665, targetCompactKey := 93503792568611121, targetNum := "L1454-1-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-19", sourceId := "LEGIARTI000032580215", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277382961, targetCompactKey := 371846259487793, targetNum := "R1454-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-19-1", sourceId := "LEGIARTI000032577903", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277382964, targetCompactKey := 371846259487796, targetNum := "R1454-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-19-2", sourceId := "LEGIARTI000042597392", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 1323725892913, targetCompactKey := 5170804273, targetNum := "446-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-21", sourceId := "LEGIARTI000032580227", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20198968, targetCompactKey := 20198968, targetNum := "468", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-24", sourceId := "LEGIARTI000053224012", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335575226985779, targetCompactKey := 365249189524275, targetNum := "L1423-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-24", sourceId := "LEGIARTI000053224012", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335575226985783, targetCompactKey := 365249189524279, targetNum := "L1423-7", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1454-24", sourceId := "LEGIARTI000053224012", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907258108358963, targetCompactKey := 95192642378477875, targetNum := "R1423-13", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-26", sourceId := "LEGIARTI000049816257", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335566653893945, targetCompactKey := 371846225802297, targetNum := "R1234-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-28", sourceId := "LEGIARTI000039726274", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038068, targetCompactKey := 95192642428875060, targetNum := "R1454-14", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-7", sourceId := "LEGIARTI000032580207", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 85907266664739640, targetCompactKey := 93503792551637816, targetNum := "L1441-38", refSource := RefSource.liens, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-9", sourceId := "LEGIARTI000053224016", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335575226985779, targetCompactKey := 365249189524275, targetNum := "L1423-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1454-9", sourceId := "LEGIARTI000053224016", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335575226985783, targetCompactKey := 365249189524279, targetNum := "L1423-7", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1454-9", sourceId := "LEGIARTI000053224016", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907258108358963, targetCompactKey := 95192642378477875, targetNum := "R1423-13", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-10", sourceId := "LEGIARTI000042597386", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20199476, targetCompactKey := 20199476, targetNum := "484", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-10", sourceId := "LEGIARTI000042597386", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20199478, targetCompactKey := 20199478, targetNum := "486", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-10", sourceId := "LEGIARTI000042597386", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20199480, targetCompactKey := 20199480, targetNum := "488", refSource := RefSource.text, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-10", sourceId := "LEGIARTI000042597386", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20199730, targetCompactKey := 20199730, targetNum := "492", refSource := RefSource.text, codeExplicit := true, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1455-10", sourceId := "LEGIARTI000042597386", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20263220, targetCompactKey := 20263220, targetNum := "514", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-11", sourceId := "LEGIARTI000018535964", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575293963569, targetCompactKey := 371846259552561, targetNum := "R1461-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-11", sourceId := "LEGIARTI000018535964", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575293963570, targetCompactKey := 371846259552562, targetNum := "R1461-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-12", sourceId := "LEGIARTI000039726087", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 1323792674097, targetCompactKey := 5171065137, targetNum := "481-1", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-12", sourceId := "LEGIARTI000039726087", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038328, targetCompactKey := 95192642428875320, targetNum := "R1454-28", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-12", sourceId := "LEGIARTI000039726087", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277448497, targetCompactKey := 371846259488049, targetNum := "R1455-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-12", sourceId := "LEGIARTI000039726087", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277448500, targetCompactKey := 371846259488052, targetNum := "R1455-4", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1455-12", sourceId := "LEGIARTI000039726087", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277448504, targetCompactKey := 371846259488056, targetNum := "R1455-8", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-12", sourceId := "LEGIARTI000039726087", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277448505, targetCompactKey := 371846259488057, targetNum := "R1455-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-2", sourceId := "LEGIARTI000018535986", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335575226985779, targetCompactKey := 365249189524275, targetNum := "L1423-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-2", sourceId := "LEGIARTI000018535986", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335575226985781, targetCompactKey := 365249189524277, targetNum := "L1423-5", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-2", sourceId := "LEGIARTI000018535986", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907258108358961, targetCompactKey := 95192642378477873, targetNum := "R1423-11", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-2", sourceId := "LEGIARTI000018535986", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907258108358962, targetCompactKey := 95192642378477874, targetNum := "R1423-12", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-8", sourceId := "LEGIARTI000018535972", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038064, targetCompactKey := 95192642428875056, targetNum := "R1454-10", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-9", sourceId := "LEGIARTI000039624958", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 79158, targetCompactKey := 79158, targetNum := "56", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-9", sourceId := "LEGIARTI000039624958", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277251889, targetCompactKey := 371846259487281, targetNum := "R1452-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-9", sourceId := "LEGIARTI000039624958", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277251890, targetCompactKey := 371846259487282, targetNum := "R1452-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1455-9", sourceId := "LEGIARTI000039624958", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277251892, targetCompactKey := 371846259487284, targetNum := "R1452-4", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1455-9-1", sourceId := "LEGIARTI000053209915", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277448498, targetCompactKey := 371846259488050, targetNum := "R1455-2", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1456-1", sourceId := "LEGIARTI000032580249", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 335566653959481, targetCompactKey := 365249156035897, targetNum := "L1235-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1456-2", sourceId := "LEGIARTI000032580255", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907271010038064, targetCompactKey := 95192642428875056, targetNum := "R1454-10", refSource := RefSource.liens, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1456-5", sourceId := "LEGIARTI000032580269", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277514034, targetCompactKey := 371846259488306, targetNum := "R1456-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1457-1", sourceId := "LEGIARTI000018535948", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20132913, targetCompactKey := 20132913, targetNum := "341", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1457-1", sourceId := "LEGIARTI000018535948", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20133173, targetCompactKey := 20133173, targetNum := "355", refSource := RefSource.text, codeExplicit := true, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1461-1", sourceId := "LEGIARTI000032580273", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277317426, targetCompactKey := 371846259487538, targetNum := "R1453-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1463-1", sourceId := "LEGIARTI000034742177", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277251889, targetCompactKey := 371846259487281, targetNum := "R1452-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1463-1", sourceId := "LEGIARTI000034742177", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277251892, targetCompactKey := 371846259487284, targetNum := "R1452-4", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1471-2", sourceId := "LEGIARTI000032580285", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575310740785, targetCompactKey := 371846259618097, targetNum := "R1471-1", refSource := RefSource.liens, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1521-1", sourceId := "LEGIARTI000038146011", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1315135630643, targetCompactKey := 1426771423539, targetNum := "L241-3", refSource := RefSource.both, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1523-1", sourceId := "LEGIARTI000033232240", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85907266664739128, targetCompactKey := 95192642411901240, targetNum := "R1441-18", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1523-1", sourceId := "LEGIARTI000033232240", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575260409139, targetCompactKey := 371846259421491, targetNum := "R1441-3", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1523-1", sourceId := "LEGIARTI000033232240", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575260409142, targetCompactKey := 371846259421494, targetNum := "R1441-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1523-1", sourceId := "LEGIARTI000033232240", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575260409143, targetCompactKey := 371846259421495, targetNum := "R1441-7", refSource := RefSource.text, codeExplicit := false, isRangeEnd := true, isAncienneSrc := false },
  { sourceNum := "R1523-4", sourceId := "LEGIARTI000018535868", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277317426, targetCompactKey := 371846259487538, targetNum := "R1453-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1523-5", sourceId := "LEGIARTI000018535866", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575277579570, targetCompactKey := 371846259488562, targetNum := "R1457-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1523-5", sourceId := "LEGIARTI000018535866", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575293963569, targetCompactKey := 371846259552561, targetNum := "R1461-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1523-5", sourceId := "LEGIARTI000018535866", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575293963570, targetCompactKey := 371846259552562, targetNum := "R1461-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-1", sourceId := "LEGIARTI000037560590", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335566636920113, targetCompactKey := 371846225735985, targetNum := "R1221-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-10", sourceId := "LEGIARTI000042650132", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575226985780, targetCompactKey := 371846259290932, targetNum := "R1423-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-11", sourceId := "LEGIARTI000042650140", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 85907266664739124, targetCompactKey := 93503792551637300, targetNum := "L1441-14", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-11", sourceId := "LEGIARTI000042650140", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 85907266664739125, targetCompactKey := 93503792551637301, targetNum := "L1441-15", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-11", sourceId := "LEGIARTI000042650140", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575226985781, targetCompactKey := 371846259290933, targetNum := "R1423-5", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-11", sourceId := "LEGIARTI000042650140", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575260409137, targetCompactKey := 371846259421489, targetNum := "R1441-1", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-12", sourceId := "LEGIARTI000042650148", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 21992258075739893042, targetCompactKey := 93503792518213938, targetNum := "L1423-1-2", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-12", sourceId := "LEGIARTI000042650148", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575226985782, targetCompactKey := 371846259290934, targetNum := "R1423-6", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-13", sourceId := "LEGIARTI000042650152", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575260409140, targetCompactKey := 371846259421492, targetNum := "R1441-4", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-14", sourceId := "LEGIARTI000042650156", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 336661903977777, targetCompactKey := 365253434356273, targetNum := "L2152-1", refSource := RefSource.text, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-14", sourceId := "LEGIARTI000042650156", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575260409145, targetCompactKey := 371846259421497, targetNum := "R1441-9", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-2", sourceId := "LEGIARTI000037560592", targetCodeIdx := 23, targetPrefix := 2, targetStemKey := 342159495344435, targetCompactKey := 371871979090227, targetNum := "R717-13", refSource := RefSource.text, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-2", sourceId := "LEGIARTI000037560592", targetCodeIdx := 23, targetPrefix := 2, targetStemKey := 342159495344438, targetCompactKey := 371871979090230, targetNum := "R717-16", refSource := RefSource.text, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-2", sourceId := "LEGIARTI000037560592", targetCodeIdx := 23, targetPrefix := 2, targetStemKey := 342163706426164, targetCompactKey := 371871995540276, targetNum := "R722-34", refSource := RefSource.text, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-2", sourceId := "LEGIARTI000037560592", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335566636920114, targetCompactKey := 371846225735986, targetNum := "R1221-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-2", sourceId := "LEGIARTI000037560592", targetCodeIdx := 28, targetPrefix := 2, targetStemKey := 1315135761714, targetCompactKey := 1452541227826, targetNum := "R243-2", refSource := RefSource.text, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-3", sourceId := "LEGIARTI000037560599", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335566636920114, targetCompactKey := 371846225735986, targetNum := "R1221-2", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-4", sourceId := "LEGIARTI000037560601", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85905059051548979, targetCompactKey := 95192633788412211, targetNum := "R1221-13", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-4", sourceId := "LEGIARTI000037560601", targetCodeIdx := 28, targetPrefix := 2, targetStemKey := 336674754998585, targetCompactKey := 371850554323257, targetNum := "R243-19", refSource := RefSource.text, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-5", sourceId := "LEGIARTI000037560604", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85905059118657842, targetCompactKey := 95192633788674354, targetNum := "R1225-12", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-5", sourceId := "LEGIARTI000037560604", targetCodeIdx := 28, targetPrefix := 1, targetStemKey := 1328020532529, targetCompactKey := 1426821755185, targetNum := "L541-1", refSource := RefSource.text, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-6", sourceId := "LEGIARTI000037560608", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 85905063380071218, targetCompactKey := 95192633805321010, targetNum := "R1233-32", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-7", sourceId := "LEGIARTI000037560613", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 21991699523833179441, targetCompactKey := 95192633855652913, targetNum := "R1263-4-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-8", sourceId := "LEGIARTI000037560615", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 21991699523833310513, targetCompactKey := 95192633855653425, targetNum := "R1263-6-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1524-9", sourceId := "LEGIARTI000042650476", targetCodeIdx := 0, targetPrefix := 2, targetStemKey := 335575226985777, targetCompactKey := 371846259290929, targetNum := "R1423-1", refSource := RefSource.both, codeExplicit := false, isRangeEnd := false, isAncienneSrc := false }
]

def expectedUnresolved : List Ref := [
  { sourceNum := "R1454-7", sourceId := "LEGIARTI000032580207", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 85907266664739640, targetCompactKey := 93503792551637816, targetNum := "L1441-38", refSource := RefSource.liens, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1457-1", sourceId := "LEGIARTI000018535948", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20133173, targetCompactKey := 20133173, targetNum := "355", refSource := RefSource.text, codeExplicit := true, isRangeEnd := true, isAncienneSrc := false }
]

def expectedR0 : List Ref := []

def expectedR1 : List Ref := []

def expectedR1Typo : List Ref := []

def expectedR2 : List Ref := [
  { sourceNum := "R1454-7", sourceId := "LEGIARTI000032580207", targetCodeIdx := 0, targetPrefix := 1, targetStemKey := 85907266664739640, targetCompactKey := 93503792551637816, targetNum := "L1441-38", refSource := RefSource.liens, codeExplicit := true, isRangeEnd := false, isAncienneSrc := false },
  { sourceNum := "R1457-1", sourceId := "LEGIARTI000018535948", targetCodeIdx := 11, targetPrefix := 0, targetStemKey := 20133173, targetCompactKey := 20133173, targetNum := "355", refSource := RefSource.text, codeExplicit := true, isRangeEnd := true, isAncienneSrc := false }
]

def expectedR3Level : List Ref := []

def expectedR3Code : List Ref := []

def expectedR3Ambig : List Ref := []

theorem keys_match_text :
    allRefs.all refKeysConsistent = true := by decide

theorem unresolved_exact :
    allRefs.filter (fun r => !resolves liveIdx r) = expectedUnresolved := by decide

theorem unresolved_not_mem_liveIdx :
    ∀ r ∈ expectedUnresolved, ¬ liveIdx.Mem (makeCodeKey r.targetCodeIdx r.targetPrefix r.targetStemKey) :=
  not_mem_liveIdx_of_unresolved liveIdx_valid unresolved_exact

theorem r0_not_yet_in_force_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r0NotYetInForce) = expectedR0 :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r1_missing_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r1Missing) = expectedR1 :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r1_typography_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r1Typography) = expectedR1Typo :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r2_repealed_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r2Repealed) = expectedR2 :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r3_wrong_level_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r3WrongLevel) = expectedR3Level :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r3_wrong_code_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r3WrongCode) = expectedR3Code :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem r3_ambiguous_code_exact :
    allRefs.filter (fun r => classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx r == .r3AmbiguousCode) = expectedR3Ambig :=
  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)

theorem counts_ok : allRefs.length = 99 ∧ expectedUnresolved.length = 2 ∧ expectedR0.length = 0 ∧ expectedR1.length = 0 ∧ expectedR1Typo.length = 0 ∧ expectedR2.length = 2 ∧ expectedR3Level.length = 0 ∧ expectedR3Code.length = 0 ∧ expectedR3Ambig.length = 0 := by decide

end CodeDuTravail.Shards.RegPart1_D
