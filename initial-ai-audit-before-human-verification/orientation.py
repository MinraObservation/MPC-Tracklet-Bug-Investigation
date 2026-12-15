"""Compare two Gaia fields to detected peaks without using header sky coordinates."""
import itertools
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.spatial import cKDTree
from astropy.io import fits


def peaks(path):
    image = fits.getdata(path).astype(float)
    smoothed = gaussian_filter(image, 1.3)
    y, x = np.where(smoothed == maximum_filter(smoothed, 11))
    keep = (y > 6) & (x > 6) & (y < image.shape[0]-7) & (x < image.shape[1]-7)
    x, y = x[keep], y[keep]
    points = []
    for i in np.argsort(smoothed[y, x])[::-1][:250]:
        u, v = x[i], y[i]
        cut = image[v-5:v+6, u-5:u+6]
        weights = np.maximum(cut - np.median(cut), 0)
        yy, xx = np.indices(cut.shape) - 5
        if weights.sum():
            points.append([u + np.average(xx, weights=weights),
                           v + np.average(yy, weights=weights)])
    return np.array(points)


def stars(path):
    raw = np.genfromtxt(path, delimiter='\t', skip_header=41)
    good = np.isfinite(raw).all(axis=1) & (raw[:, 4] > 14) & (raw[:, 4] < 19)
    ra, dec, pmra, pmdec, _ = raw[good].T
    scale = np.cos(np.deg2rad(np.median(dec)))
    return np.column_stack(((ra-np.median(ra))*3600*scale - .0101*pmra,
                            (dec-np.median(dec))*3600 - .0101*pmdec))


def match(points, sky):
    # Find a translation using alternating Gaia rows. Count unused stars separately.
    train, test = sky[::2], sky[1::2]
    tree = cKDTree(points)
    results = []
    for swap, east, north in itertools.product([False, True], [1, -1], [1, -1]):
        matrix = np.diag([east, north]) / .396
        if swap:
            matrix = matrix[:, ::-1]
        model = train @ matrix
        offsets = (points[None, :, :] - model[:, None, :]).reshape(-1, 2)
        counts = cKDTree(offsets).query_ball_point(offsets, 2, return_length=True)
        shift = offsets[counts.argmax()]
        shift = np.median(offsets[np.linalg.norm(offsets-shift, axis=1) < 2], axis=0)
        def score(sample):
            distances, indices = tree.query(sample @ matrix + shift)
            return len(set(indices[distances < 1.5]))
        results.append((score(train), score(test), swap, east, north))
    return sorted(results, key=lambda row: -row[0])


for field, prefix, bands in [(409, '', 'rig'), (444, 'p', 'rg')]:
    for band in bands:
        points = peaks(prefix+band+'.fit.gz')
        for catalog in ['f5', 'pg']:
            results = match(points, stars(catalog))
            print(field, band, catalog, 'train/check/swap/east/north', results)
