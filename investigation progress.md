# Stripe 82 investigation progress

15 December 2026 · Preliminary AI audit · Human verification pending

## 1. Establish the sample before testing the sky positions

**Why.** The [SkyDex candidate](https://skydex.org/mpc-itf-stripe82-ra-reflection) reports 161,268 of 226,195 tracklets reflected across RA zero. A changing file and a different selection can change that denominator. Count positions separately from tracklets.

**Expectation.** A scan spanning zero should ordinarily include RA hours near 23 and 00. Inspect the original text before converting angles. A missing branch warrants a scan check, but sky coverage alone could produce an asymmetry.

**Check and finding.** I decompressed the [MPC ITF](https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz) snapshot dated December 15 and counted 8,928,197 rows. Gzip SHA-256 was `846488cd0f39f21b17b9c1746824bd6afd3a1ab3189547092bf435cfb211f0f2`. Extracting columns 78–80 for 705 and 645 reproduced both cached extracts byte for byte, with 452,912 and 26,825 rows respectively.

At 705 in 2005–06 I selected six lowercase hexadecimal characters in columns 6–11 followed by a space. Of 226,291 IDs, 188 occurred once and 226,103 twice. Both observations of each pair fall on the same UTC date. In timestamp order, the counts by literal RA hour were

| Hour | First | Second |
|---|---:|---:|
| 00 | 87,315 | 87,316 |
| 01 | 62,403 | 62,402 |
| 02 | 45,688 | 45,688 |
| 03 | 30,554 | 30,554 |
| 04 | 143 | 143 |
| All other hours | 0 | 0 |

The missing western branch is present in the text itself. This proxy has 92 fewer pairs than the December 14 report. We cannot attribute the difference to a specific file change without matching both ID lists.
