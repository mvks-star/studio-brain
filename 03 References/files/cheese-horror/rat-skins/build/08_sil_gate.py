"""Silhouette tools for the rat job.
sil.py mask IMG OUT          -> silhouette mask (alpha if present, else flood-fill of light background)
sil.py iou REF_MASK REN_MASK -> registered IoU (same canvas), bbox of each, IoU after bbox alignment
"""
import sys
import numpy as np
import cv2
from PIL import Image


def mask(path):
    im = Image.open(path)
    if im.mode == "RGBA" and np.asarray(im)[..., 3].min() < 128:
        return np.asarray(im)[..., 3] > 128
    a = np.asarray(im.convert("RGB"))
    h, w = a.shape[:2]
    ff = (a.min(axis=2) > 219).astype(np.uint8)
    m = np.zeros((h + 2, w + 2), np.uint8)
    for x in range(w):
        for y in (0, h - 1):
            if ff[y, x] == 1:
                cv2.floodFill(ff, m, (x, y), 2)
    for y in range(h):
        for x in (0, w - 1):
            if ff[y, x] == 1:
                cv2.floodFill(ff, m, (x, y), 2)
    s = ff != 2
    n, lab, st, _ = cv2.connectedComponentsWithStats(s.astype(np.uint8), 8)
    return lab == 1 + int(np.argmax(st[1:, 4]))


def bbox(s):
    ys, xs = np.nonzero(s)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def iou(a, b):
    return float((a & b).sum() / max(1, (a | b).sum()))


if __name__ == "__main__":
    if sys.argv[1] == "mask":
        s = mask(sys.argv[2])
        Image.fromarray((s * 255).astype(np.uint8)).save(sys.argv[3])
        print("bbox", bbox(s), "area", int(s.sum()))
    else:
        a = mask(sys.argv[2]); b = mask(sys.argv[3])
        b = cv2.dilate(b.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0   # the ref has a ~2 px black toon outline
        ba, bb = bbox(a), bbox(b)
        print("ref bbox", ba, "ren bbox", bb)
        print("registered IoU %.3f" % iou(a, b))
        # rows: width profile in 10 bands of ref height
        y0, y1 = ba[1], ba[3]
        for i in range(10):
            r0 = y0 + (y1 - y0) * i // 10; r1 = y0 + (y1 - y0) * (i + 1) // 10
            wa = a[r0:r1].sum(axis=1).mean(); wb = b[r0:r1].sum(axis=1).mean()
            print("band %d ref %.0f ren %.0f d %+.0f" % (i, wa, wb, wb - wa))
        if len(sys.argv) > 4:
            d = np.full(a.shape + (3,), 255, np.uint8)
            d[a & b] = (160, 160, 160); d[a & ~b] = (220, 40, 40); d[~a & b] = (40, 80, 220)
            Image.fromarray(d).save(sys.argv[4])
