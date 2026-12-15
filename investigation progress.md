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

## 2. Test the sign against SDSS scan times

**Why.** An image display can reverse east and west. A telescope log gives a test independent of how the image is displayed.

**Expectation.** If the printed sky coordinates are right, they should follow the signed scan through zero. If a sign has been lost, the absolute value of the scan should follow the reported RA on both sides.

**Finding.** [audit.py](initial-ai-audit-before-human-verification/audit.py) uses the DR7 start RA plus elapsed seconds × 360.985647/86400. Read the **unique** lines in [audit.log](initial-ai-audit-before-human-verification/audit.log). They select runs by date and time alone with a 120 s margin. Earlier diagnostic lines allow RA to break ties.

| Tolerance | Reflected only | Printed only | Both | No unique run |
|---|---:|---:|---:|---:|
| 0.25° | 150,414 | 60,413 | 552 | 14,724 |
| 0.50° | 149,695 | 60,285 | 1,399 | 14,724 |
| 1.00° | 148,325 | 60,022 | 3,032 | 14,724 |

All 211,379 unique matches fit at least one sign within 0.25°. Shifting predictions by +5° leaves 1,325 matches. In 81 runs both types of exclusive match occur within the same run. This favors a fold at zero over a whole-run reversal.

**Exploratory extension.** Three-interval pairs accounted for 16,740 of 16,752 large neighbor residuals. After adjusting scan timing and using nearby IDs for unresolved votes, the 0.05° result was 158,871 reflected, 64,355 printed and 2,877 unresolved. That is 70.26% of all pairs or 71.17% of classified pairs. The adjustment was chosen after inspection. The two methods share timing assumptions. I regenerated the classification CSV and verified byte equality against the prior run. These are provisional labels.

![Run 5895 with exploratory timing adjustment](initial-ai-audit-before-human-verification/scan.png)

For offline replay in the audit folder install requirements.txt, run `gzip -dc rows.gz > rows` and `python audit.py`. See [methods](initial-ai-audit-before-human-verification/methods.md) for input provenance and parameters.
