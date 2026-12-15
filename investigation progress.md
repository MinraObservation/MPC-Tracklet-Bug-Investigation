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

## 3. Check orientation and motion against Gaia stars

**Why.** Scan timing alone cannot show that a moving source occupies the predicted pixels. The two rows for 0d0c11 give 00h10m25.13s then 00h10m25.11s, or −0.300 arcsec in RA over 71.712 s. Reflection predicts +0.300 arcsec. A stationary source should stay near zero displacement.

**Test.** I repeated the r and g fits and added i to test nearly the same interval as the two records. For run 5895, camera column 2, field 409, I used SDSS header coordinates to locate Gaia DR3 stars, fitted an affine correction on 25 stars per band and checked 25 others per band. Increasing image row points east here. The initial fits below start at the same sky position in all bands, before extrapolating motion.

| Band | Approx. elapsed s | Median check error ″ | East offset ″ | North offset ″ |
|---|---:|---:|---:|---:|
| r | 0 | 0.020 | −0.035 | −0.115 |
| i | 71.73 | 0.016 | +0.263 | −0.038 |
| g | 286.92 | 0.039 | +1.165 | +0.423 |

**Finding.** Relative to r, the source moved +0.298″ east by i and +1.200″ by g. Both favor the reflected sign. The north shifts of +0.077″ and +0.538″ agree less closely with the rounded +0.100″ and extrapolated +0.400″. The reference-star errors measure registration, not the uncertainty of the moving source. The r/i association is inferred from timing. This selected example is neither a blind plate solve nor a population estimate.

The printed location was scanned about 21 minutes later in field 444. Its weak fits are inconclusive because extrapolation magnifies rounding error. [Numerical results including i](initial-ai-audit-before-human-verification/pixels.log) accompany the r/g comparison below. Field numbers refer to archive filenames. FITS FRAME counters differ across filters.

![Field 409 and later comparison field 444](initial-ai-audit-before-human-verification/fields.png)

## 4. Look for the same pattern beyond the selected IDs

**Why.** If a general angle parser or observatory convention explains the result, other western positions could show the same fold. I looked for western positions that still match as printed and for exceptions outside the selection.

**Finding.** [Comparison rows](initial-ai-audit-before-human-verification/comparison.csv) group two or more observations by site, date and ID. For the equatorial sample the tolerance is 0.5° and any time-compatible run can match. Off the equator the screen uses DR17 scan coordinates with 1.3° cross-scan and 2.5° along-scan tolerances. The screens have different sensitivities.

| Sample | Printed only (west subset) | Reflected only | Both | Neither |
|---|---:|---:|---:|---:|
| 645, Stripe 82 region, 1998–2004 | 4,546 (2,058) | 1 | 45 | 111 |
| 705, same region, 2007 | 16 (5) | 0 | 0 | 0 |
| 645 and 705, off equator, 2005–06 | 25 (6) | 0 | 0 | 6 |

Western coordinates survive in the same file. The 2007 and off-equator controls are small. A site code alone cannot identify a reduction pipeline. At 705 in the same region in 2006, two IDs outside the six-character selection also favor reflection by timing, /V4197 and q05J76T. The older exception 2016-21 needs a frame check.

The adjusted reflection labels occur in both years, 74,721 of 111,448 in 2005 and 84,150 of 114,655 in 2006. [scope.log](initial-ai-audit-before-human-verification/scope.log) includes the other years and outcomes. To replay, run python prepare.py, python audit.py and python scope.py in order.

## 5. Examine exceptions and possible repeat measurements

**Why.** An older false positive could reveal the limits of the timing screen. Two measurements of one source under different IDs could help locate where signs diverged.

**Expectation.** A real match should persist in another exposure. Near the seam a broad timing tolerance can admit the wrong field, so a weak fit alone is insufficient.

**Findings.** For 2016-21 (observed in 2002), run 3384 field 371 has a stronger r fit at the printed position than field 367 at the reflected position (peak/noise 4.37 versus 1.88). Both other bands are weak. Leave unresolved.

On 2 October 2006, [Sar0425 and 1026c0](initial-ai-audit-before-human-verification/pairs.log) differ by 24.9015° in first RA. Reflecting 1026c0 brings the first two positional separations to 0.500″ and 0.602″. The time differences are 31.968 and 32.832 seconds. The search logged the nearest match per comparison ID and sign within 120 s and 3″, yielding one reflected result and zero printed. The thresholds were chosen after noticing this case.

[Run 6425 field 338](initial-ai-audit-before-human-verification/frame_checks.log) places a source within 0.15″ of the reflected coordinates in r and i. These checks use header astrometry. The timestamps and original submission history need human review before calling this a duplicate.

**Replay.** In a separate directory I expanded the two compressed extracts, verified cached inputs including 14 images, and regenerated five logs, two CSVs and two plots byte for byte. This tests the cached data path. Fresh archive downloads remain untested. [Replay instructions](initial-ai-audit-before-human-verification/README.md#replay).

## 6. Identify the sky footprint without the FITS sky transform

**Why.** Section 3 started from the header solution. A shared coordinate mistake could bias that check. Can the pattern of background stars alone distinguish the two candidate fields and the direction of increasing RA?

**Expectation.** One Gaia field should match many unused stars in one orientation. If the frames were swapped, the opposite field should win. If the east direction were reversed, the negative east sign should win.

**Method.** [orientation.py](initial-ai-audit-before-human-verification/orientation.py) reads pixel intensities, without using sky header keywords, asTrans or ITF rows. The two preselected Gaia queries are centered at 357.3953° (f5) and 2.6047° (pg). I tried all eight axis permutations and signs at 0.396″ per pixel. For each, I estimated translation by clustering offsets between the 250 brightest smoothed peaks and alternating Gaia rows after magnitude and finite-value cuts. I counted distinct peaks within 1.5 pixels of the other rows. Scores count matches, not the total stars in a catalog.

| Field | Band | Western check matches | Eastern check matches |
|---|---|---:|---:|
| 409 | r | 25 | 0 |
| 409 | i | 25 | 0 |
| 409 | g | 25 | 0 |
| 444 | r | 0 | 19 |
| 444 | g | 0 | 22 |

**Finding.** In every frame the winning orientation places east along increasing pixel row and north along increasing column. All seven other orientations had zero check matches. [Full scores](initial-ai-audit-before-human-verification/orientation.log) list training and check matches followed by axis swap, east sign and north sign. The same stars can recur across bands. This is a choice between two known regions at a fixed scale, not an unrestricted sky search.

**Interpretation.** The observed star pattern places field 409 west of zero, while the first ITF row for 0d0c11 places it east. Normal wrapping of −2.604708° gives 357.395292°, whereas +2.604708° is a different direction. A display reversal or a sign error in our header conversion cannot account for the star-pattern result. Association of the moving source with the ID still depends on timing and position.

**Open questions.** Compare original submitted rows with archived ingestion and export records to locate the earliest sign change. Independently sample more images on both sides. This audit did not reproduce the parent’s full detector-transform, catalog or orbital-linkage analyses. It does not establish the exact affected count or assign responsibility.

## 7. Test the field assignment against detector clocks

**Review trail.** Grok's adversarial review accepted that Gaia identifies the western field but asked whether the ID belongs to a different exposure. It also raised chance coincidence, target selection, timing conventions and shared data sources. These are hypotheses for sections 7–10. The review did not independently verify the time mapping. Its roughly 25° example pertains to Sar0425, while the two RA hypotheses for 0d0c11 differ by 5.2094°.

**Expectation.** If field 444 belongs to the record, its detector clock should agree about as well as 409 or better. Test actual header timestamps without using the run start or scan vote.

**Method.** [timing.py](initial-ai-audit-before-human-verification/timing.py) uses the first-row TAI readout, zero-based fitted row × C_OBS in microseconds and subtracts half EXPTIME to estimate the integration midpoint. This assumes uniform integration ending at readout. Convert with Astropy to UTC and compare both clock labels to the decimal day. For field 444 use the predicted row, since we have no secure detection. Five decimal places in days give 0.864 s steps. Millisecond output is computational precision only.

**Finding.** [Clock residuals](initial-ai-audit-before-human-verification/timing.log) are record minus modeled midpoint in seconds.

| ID and frame | UTC residual | TAI label residual |
|---|---:|---:|
| 0d0c11, 409 r | +31.600 | −0.400 |
| 0d0c11, 409 i | +31.561 | −0.439 |
| 0d0c11, 444 r | −1214.948 | −1246.948 |
| Sar0425, 338 r | +0.376 | −32.624 |
| Sar0425, 338 i | −0.475 | −33.475 |
| 1026c0, 338 r | +32.344 | −0.656 |
| 1026c0, 338 i | +32.357 | −0.643 |

The eastern field misses by over 20 minutes under either convention. For the same candidate source in 338, Sar0425 tracks UTC and 1026c0 tracks the numeric TAI label much more closely. TAI leads UTC by 32 s in November 2005 and 33 s in October 2006. Some residuals exceed half a timestamp step. A clock-label issue is plausible, with truncation or other timing conventions still open. This check shares the frames and fitted rows with earlier sections. It does not establish identity or the origin of the discrepancy.

## 8. Measure chance alignments in the same frames

**Why.** Grok suggested that the western moving source could be unrelated. How often does a random starting point in these particular images pass a comparable test?

**Expectation and design.** A stationary source can be bright in all three images but should miss the predicted +1.2″ east displacement. [controls.py](initial-ai-audit-before-human-verification/controls.py) draws 100,000 independent uniform starting points inside the r frame, excluding a 20-pixel radius around 0d0c11 and a border. It projects the same fixed +0.3″ east and +0.1″ north step at 0, 1 and 4 intervals into r/i/g using header WCS. Both candidate and controls use positive-flux centroids in a 7×7 box with a surrounding sky rim. Require a peak/noise floor in each image, each centroid within tolerance of its prediction and r-to-g displacement error within the same tolerance. This is a shape and brightness screen, without calibrated magnitudes.

**Finding.** The candidate's weakest peak/noise was 17.54, maximum position error 0.071″ and displacement error 0.114″. It passed all six screens. [Full counts](initial-ai-audit-before-human-verification/controls.log) show 251 controls bright enough at threshold 6, three also within 0.5″ in all frames and zero passing the displacement cut. At 0.3″ all three thresholds returned zero controls. At threshold 4 and 0.5″, three passed everything.

For zero successes the one-sided 95% binomial upper bound on the passing fraction of the sampled area is 0.0030%. This is conditional on the fixed images, path and cuts. It is **not** the probability that the ID is wrong. The example was already known, thresholds were exploratory, and catalog candidates are not uniform random pixels. A wrong association is harder to explain by a generic background coincidence but systematic selection remains possible.

## 9. Repeat on a fixed sample beyond 0d0c11

**Why.** A striking example chosen in advance may be atypical. If the timing relation generalizes, timestamp-selected frames should contain the indicated side of the sky, and bright sources should lie close to both positions.

**Selection.** Before examining new pixels I generated [draw.json](initial-ai-audit-before-human-verification/draw.json) using [sample.py](initial-ai-audit-before-human-verification/sample.py). Take the first three IDs by seeded SHA-256 order per run and scan sign. The reflected/printed pools were 124/106 for 5895 and 589/308 for 6425. Restrict to camera columns 2 and 4, pairs about 71.7 s apart, away from the reference fields and field edges. Use the first timestamp, a TAI midpoint hypothesis and one known r readout per run to predict field number. Do not use the RA magnitude to choose the field. All 24 requested frames were obtained. No replacements. This is a stratified holdout from image fitting only. Run selection, scan labels and clock model use prior information.

**Findings.** [Results](initial-ai-audit-before-human-verification/sample.log) list both hypotheses for both frames. In all 12 pairs the predicted side landed inside both images, and the opposite side fell outside. These are footprint matches. They reuse SDSS WCS and correlate with the timing screen.

For a separate pixel check, require each r and i centroid within 0.3″ of the predicted position and vary the minimum peak/noise in both images. These descriptive cuts are exploratory.

| Floor | Reflected out of 6 | Printed out of 6 |
|---|---:|---:|
| 4 | 4 | 2 |
| 6 | 2 | 1 |
| 8 | 1 | 0 |

The bright fit for 103f8a misses by over 1″ in both bands. Several others are faint. Do not count these as confirmed recoveries. This two-band test alone cannot establish motion. In all 24 predictions the numeric record was within 0.93 s of the modeled TAI label. UTC differences clustered near 31–32 s in 2005 and 32–33 s in 2006, including printed-sign controls. The field selection already assumed TAI, so a wider catalog test is needed. These twelve targets cannot estimate the population fraction.

**Replay.** After generating classifications.csv, run python sample.py and compare with draw.json. Run python download.py then sha256sum -c sample.sha256 and python check_sample.py. The checks use the same centroid routine as section 8. Peak/noise is descriptive. The error columns are in arcseconds and the clock columns in seconds.

## 10. Trace a known object through historical records

**Why.** Grok's remaining alternative was an unrelated moving source in the western field. A pre-existing identification and predicted orbit provide a stronger check than another fit to those pixels. A historical comparison may also distinguish the sky measurement from a later reporting error.

**Expectation.** If the association is right, a historical catalog should place a source near the western position in the same run and field. Check any numbered identification against MPC published observations and a topocentric orbit prediction. Look for disagreement as well as agreement.

### Direct archive comparison

[historical.py](initial-ai-audit-before-human-verification/historical.py) compares both signs of the first ITF position with the [fourth SDSS Moving Object Catalog](https://faculty.washington.edu/ivezic/sdssmoc/sdssmoc.html) without scan votes, field numbers or fitted timing corrections. Require the same numeric day, clock labels within 180 seconds and separation within 1″ in the signed RA/Dec plane. The broad time window allows clock differences. This is a coordinate cross-match, without orbit fitting or enforcing unique IDs across different pairs.

| Outcome | Pairs |
|---|---:|
| Reflected only | 23,761 |
| Printed only | 378 |
| Multiple hits | 0 |
| Neither on a covered date | 107,847 |
| No ADR4 records that date | 94,117 |

Moving every query 30″ north yielded zero matches. [Output](initial-ai-audit-before-human-verification/historical.log) shows strong selection by date and sky coverage. The matching subset cannot estimate overall prevalence. ADR4 shares SDSS data with these images.

### The 0d0c11 identification

ADR4 record sec1ac lists run 5895, column 2, field 409, row 926.980 and column 1896.790. It identifies (140116) 2001 SX137 at RA 357.395279°, Dec −0.638042°, with along-scan velocity +0.0978°/day. Compare the earlier r fit at row 926.53, column 1896.23. Pixel origin conventions may differ.

The [MPC Observations API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/) returned [two site 645 observations](initial-ai-audit-before-human-verification/mpc645.json) under tracklet 0000016-6v, reference MPS 389981. The first position equals the ADR4 coordinates to the quoted precision. Its UTC time 05:12:41.501 differs from the modeled r midpoint by +0.237 s. The first reflected ITF position is 0.069″ away. The site 645 pair spans 299.981 s versus 71.712 s for 705. Do not pair their second rows as simultaneous detections.

[JPL Horizons](initial-ai-audit-before-human-verification/horizons.log), solution 45, at Apache Point (705) gives an interpolated ICRF position 0.134″ from the first reflected ITF point at that site 645 epoch and eastward motion +15.012″/hour. [Calculation](initial-ai-audit-before-human-verification/provenance.log) uses linear interpolation between adjacent one-minute predictions. The orbit may incorporate related observations. Neither the two catalogs nor the orbit should be treated as independent experiments.

**Timing caveat.** The site 705 label is 31.363 s later than the first 645 UTC observation. ADR4's numeric MJD is a further 32.832 s later than the 705 label despite documentation labeling it TAI. Among one-step matches the median ADR4 minus ITF offset is 32.832 s for both signs. A simple UTC/TAI conversion does not reconcile all three. The timing discrepancy and the RA sign may have different origins. Do not apply a blanket time correction.

**Boundary of the evidence.** A known asteroid at the western position, with compatible timing and motion, strongly supports the association. The [ITF description](https://www.minorplanetcenter.net/iau/ITF/ReadMe.txt) allows repeated observations. A designation query for 0d0c11 failed to resolve the ID. The [submission status endpoint](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/submission-status/) requires a submission ID. The public 645 entry is a separate record. Neither it nor ADR4 establishes what was transmitted for 705. The original signed submission, timestamp convention and ingestion/export history remain needed to locate the first divergence. No external submission or contact was made.
