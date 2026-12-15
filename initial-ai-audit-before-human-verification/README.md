# Initial AI audit findings before human verification

**Preliminary • 15 December 2026 • Human review pending**

This investigation tests the [Stripe 82 RA reflection reported by David Jiménez Alba](https://skydex.org/mpc-itf-stripe82-ra-reflection) against Minor Planet Center Isolated Tracklet File records, SDSS observing logs and corrected frames, and Gaia DR3 reference stars. It tests the published positions. It cannot establish the responsible software or organization, validate every detection, or justify changes to individual catalog entries.

## Main result

The first-position RAs in one group of two-observation records fold around zero while the telescope continues across it. Both observing years show the pattern. The file snapshot is from December 15, one day after the parent audit's snapshot. These dates describe file revisions, not separate telescope exposures.

| Year | Reflected | As printed | Unresolved | Total |
|---|---:|---:|---:|---:|
| 2005 | 74,721 | 34,638 | 2,089 | 111,448 |
| 2006 | 84,150 | 29,717 | 788 | 114,655 |

These are the exploratory timing-adjusted results for six-character lowercase hexadecimal IDs at site 705. See [methods and caveats](methods.md) for the simpler scan-only check and the filter timing assumption. Classification is a hypothesis for review, not corrected astrometry.

![The first positions in run 5895 trace a V while the scan crosses zero](scan.png)

![Comparison of reflected and published positions for 0d0c11](fields.png)

## Can we reproduce the pattern elsewhere?

The [comparison table](comparison.csv) groups at least two rows by UTC date, site and identifier, excluding the original selection. Each group contributes its first observation. A match means the scan could contain that coordinate. Only selected cases received image checks.

| Comparison | Published only | Reflected only | Both | Neither |
|---|---:|---:|---:|---:|
| Stripe 82 region, 645, 1998–2004 | 4,546 | 1 | 45 | 111 |
| Stripe 82 region, 705, 2007 | 16 | 0 | 0 | 0 |
| Outside equatorial band, 645 and 705, 2005–06 | 25 | 0 | 0 | 6 |

The older sample contains 2,058 unambiguous published matches west of zero. Five 2007 groups and six off-equator matches are west of zero. The latter two samples are small. Different identifiers may reflect different submission pipelines. These comparisons cannot rule out problems elsewhere.

For the Stripe 82 screen, require |Dec| ≤ 1.3°, |signed RA| < 66°, a logged run within 120 seconds and an RA residual under 0.5°. The single older flag, 2016-21 from 2002, is close to the seam. The r frame favors the printed position in field 371 over the reflected position in 367. The other bands are weak. Keep this case unresolved. Two further 705 groups outside the original ID selection, /V4197 and q05J76T, favor reflection in 2006 on Stripe 82 by timing alone.

For |Dec| > 1.3° use the [DR17 run table](https://data.sdss.org/sas/dr17/eboss/photoObj/photoRunAll-dr17.par) and rotate each hypothesis into each same-date scan's great-circle coordinates. Allow 1.3° across the scan and 2.5° along it because reference MJD is rounded to 0.01 day. Approximate field spacing is 0.15° with a 1° endpoint margin. Matched stripes include 17, 19, 20, 79, 1188, 1374, 1540, 1600 and 1660. This does not cover every stripe or all SDSS observations. Other telescopes may also use the site codes.

## Priority for human review — 2 October 2006

[Five original rows](pairs.log) include Sar0425 and 1026c0. Their first positions differ by about 24.9° as printed and 0.50 arcsec after reflecting 1026c0. The second positions agree to about 0.60 arcsec after reflection. Their timestamps differ by 31.97 and 32.83 seconds. A search across site 705 on each UTC date in 2005–06 using first points within 120 seconds and 3 arcsec yielded one such reflected pair and zero as printed across the two ID groups. These exploratory cuts were chosen after spotting the candidate.

Run 6425, column 4, field 338 shows a source within 0.15 arcsec of the reflected positions in r and i using the SDSS header solution. Sar0425 is about 0.51 arcsec away in both frames. These may be two reductions of the same source. Check timestamp conventions, astrometry and original submission metadata before identifying them as duplicates. The comparison cannot establish which processing step introduced the sign discrepancy.

## Replay

Run in this folder with Python 3.12. The table checks work offline after installing dependencies. The optional image step downloads 14 SDSS frames and verifies their hashes.

```sh
python -m pip install -r requirements.txt
python prepare.py
python audit.py
python scope.py
python pairs.py
python prepare.py --images
python fields.py
python frame_checks.py
python orientation.py
```

The site 645 extract uses the same fixed columns as the 705 extract in [methods](methods.md). The logs preserve the replay results. The classification CSV is generated locally by audit.py. The supplementary image checks use native FITS astrometry without the local Gaia fit used for 0d0c11. Peak-to-noise ratios are descriptive. The comparison sample and image choices are exploratory and selection effects may be substantial.

## Additional checks for sections 7–10

After the replay above, run these commands from the same folder. New downloads include 24 SDSS images and the fourth SDSS moving object catalog. The final two commands are optional checks against live services. Compare their outputs with mpc645.json and horizons.log, allowing for new orbit solutions and service timestamps.

```sh
python timing.py
python controls.py
python sample.py | diff - draw.json
python download.py
sha256sum -c sample.sha256
python check_sample.py
python historical.py
python provenance.py
python provenance.py --fetch
python ephemeris.py
```

The MPC fetch uses curl. The stored MPC extract contains only selected fields for site 645 on November 23, 2005. ADR4.gz is downloaded and hash checked by historical.py. Review the [investigation log](../investigation%20progress.md) for assumptions, weak detections and unresolved timestamp conventions.
