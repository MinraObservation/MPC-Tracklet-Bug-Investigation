## Reproduction

The bundled rows are the complete code 705 extract, in file order. To rebuild from the same revision of https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz (Last-Modified 2026-12-15 15:27:18 UTC, 8,928,197 lines, gzip SHA256 846488cd0f39f21b17b9c1746824bd6afd3a1ab3189547092bf435cfb211f0f2), use

    gzip -dc itf.gz | LC_ALL=C awk 'substr($0,78,3)=="705"{print}' > rows

The live URL changes. SDSS DR7 run list f6 came from https://www.sdss2.org/dr7/coverage/sndr7.php. Credit to SDSS and the Minor Planet Center.

## How to read the results

452,912 code 705 lines, 226,465 distinct stripped IDs. A six-character lowercase hexadecimal ID and year 2005 or 2006 selected 226,291 IDs. Excluding 188 singletons gave 226,103 pairs. This is a proxy for the population in the parent. It is a different snapshot and selection. The first observation means earlier by timestamp. Every first RA is in the 0 to 5 hour range. The detector orientation cannot explain the entire distribution simply by rotating an image.

The primary check uses the published start RA plus elapsed time at 360.985647 degrees/day, without fitting to the source positions. Require exactly one date/time match with 120 seconds margin. Of 211,379 matched pairs, 150,414 agree only after reflection, 60,413 only as printed and 552 both at 0.25 degrees. The other 14,724 were left out. Adding five degrees to the scan leaves 1,325 matches to either sign. The tolerance was chosen after inspection. This is a coarse footprint check, not precision astrometry. The scan plot includes the exploratory filter adjustment below.

The first neighbor test uses opposite even/odd hex IDs within each night to predict a scan from nearby times. The residuals include two side peaks around 0.30 degrees. 16,740 of 16,752 residuals larger than 0.25 degrees occur for pairs spaced by about three filter intervals. Exploratory adjustment subtracts one 71.65 s interval for those pairs and adds 0.12 degrees to the scan zero point, based on observed residuals. This is consistent with starting one filter later. The band identities for the population are unverified. No ITF timestamps were edited.

The adjusted test uses 8 nearby opposite-parity IDs within 800 s. Require 6 or more to align within 0.045 degrees of their median scan offset for one sign and at most 2 for the other. In classifications.csv, -1 indicates reflected, +1 as printed and 0 means ambiguous or unavailable. At 0.05 degrees use the scan vote first, then the neighbor vote. 158,871 reflected, 64,355 as printed, 2,877 unresolved. These methods share timing assumptions. The adjusted 0.025 degree test has one conflicting vote. See audit.log for sensitivity. Do not use this table as a correction file.

