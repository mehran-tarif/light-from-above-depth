"""Sun azimuth in each site's image frame from acquisition metadata only, without the DTM.

Added after the main analysis (exploratory robustness check, 20 Dec 2026). Writes results/sun_azimuth_sites.csv.

Mars (HiRISE): SUB_SOLAR_AZIMUTH and NORTH_AZIMUTH from the RDR label of the observation (metadata/hirise_rdr_labels/,
  downloaded from hirise-pds.lpl.arizona.edu/PDS/RDR/). Both are measured clockwise from the right edge of the RDR
  image, so the sun bearing from north is SUB_SOLAR_AZIMUTH - NORTH_AZIMUTH. The orthoimage tiles are cut on the DTM
  grid, whose north direction is read from the DTM's map projection at its centre (equirectangular: north up; polar
  stereographic: rotated).
Moon (LROC NAC): no sun azimuth in the orthoimage label, so the sun position at START_TIME is computed at the site
  centre with skyfield and the NAIF kernels de421.bsp, moon_pa_de421_1900-2050.bpc, moon_080317.tf and pck00008.tpc
  (frame MOON_ME_DE421). The lunar orthoimages are equirectangular, north up, east right.
Light azimuth convention, as in real_test*.py: direction towards the light, clockwise from the top of the image.

usage:  python sun_geometry.py <folder with the raw source products, as in data/sources.csv> <NAIF kernel folder>
needs rasterio and skyfield (not needed for the analysis itself: the output CSV is released).
"""
import csv
import glob
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def north_in_image(dtm_path):
    """direction of north in the DTM image at its centre, clockwise from the image top (degrees)"""
    import rasterio
    from rasterio.crs import CRS
    from rasterio.warp import transform
    with rasterio.open(dtm_path) as d:
        r, c = d.height / 2, d.width / 2
        x, y = d.xy(r, c)
        wkt = d.crs.to_wkt()
        i, depth = wkt.index("GEOGCS["), 0
        for j in range(i, len(wkt)):
            depth += wkt[j] == "["
            depth -= wkt[j] == "]"
            if wkt[j] == "]" and depth == 0:
                break
        g = CRS.from_wkt(wkt[i:j + 1])
        (lon,), (lat,) = transform(d.crs, g, [x], [y])
        (x2,), (y2,) = transform(g, d.crs, [lon], [lat + 0.01])
        r2, c2 = d.index(x2, y2, op=float)
    return float(np.degrees(np.arctan2(c2 - c, -(r2 - r))) % 360)


def mars(raw):
    rows = []
    for folder in ("hirise", "hirise_new"):
        for site in sorted(os.listdir(os.path.join(raw, folder))):
            sdir = os.path.join(raw, folder, site)
            if not (os.path.isdir(sdir) and re.fullmatch(r"t\d", site)):
                continue
            dtm = glob.glob(os.path.join(sdir, "DTE*.IMG"))[0]
            obs = re.search(r"(ESP_\d{6}_\d{4})_RED", " ".join(os.listdir(sdir))).group(1)
            lab = open(os.path.join(HERE, "metadata", "hirise_rdr_labels", f"{obs}_RED.LBL")).read()
            ssa = float(re.search(r"SUB_SOLAR_AZIMUTH\s*=\s*([\d.]+)", lab).group(1))
            na = float(re.search(r"NORTH_AZIMUTH\s*=\s*([\d.]+)", lab).group(1))
            n = north_in_image(dtm)
            rows.append(dict(site=site, body="Mars", source=f"{obs}_RED.LBL", sub_solar_azimuth=ssa,
                             north_azimuth=na, north_in_image=round(n, 2), time="", lat="", lon="", sun_elevation="",
                             sun_azimuth_image=round((n + ssa - na) % 360, 2)))
    return rows


def moon(raw, kernels):
    from skyfield.api import Loader, PlanetaryConstants
    ld = Loader(kernels)
    ts, eph = ld.timescale(builtin=True), ld("de421.bsp")
    pc = PlanetaryConstants()
    pc.read_text(ld("moon_080317.tf"))
    pc.read_text(ld("pck00008.tpc"))
    pc.read_binary(ld("moon_pa_de421_1900-2050.bpc"))
    frame = pc.build_frame_named("MOON_ME_DE421")
    rows = []
    for sdir in sorted(glob.glob(os.path.join(raw, "moon", "m*"))):
        f = glob.glob(os.path.join(sdir, "NAC_DTM_*_M*CM.IMG"))[0]
        lab = open(f, "rb").read(40000).decode("latin-1")

        def g(k):
            return re.search(rf"^\s*{k}\s*=\s*([^\s<]+)", lab, re.M).group(1)
        t = ts.utc(*[float(x) for x in re.split(r"[-T:]", g("START_TIME"))])
        lat = (float(g("MAXIMUM_LATITUDE")) + float(g("MINIMUM_LATITUDE"))) / 2
        lon = (float(g("EASTERNMOST_LONGITUDE")) + float(g("WESTERNMOST_LONGITUDE"))) / 2
        alt, az, _ = (eph["moon"] + pc.build_latlon_degrees(frame, lat, lon)).at(t).observe(eph["sun"]).apparent().altaz()
        rows.append(dict(site=os.path.basename(sdir), body="Moon", source=os.path.basename(f), sub_solar_azimuth="",
                         north_azimuth="", north_in_image=0.0, time=g("START_TIME"), lat=round(lat, 4),
                         lon=round(lon, 4), sun_elevation=round(alt.degrees, 2),
                         sun_azimuth_image=round(az.degrees % 360, 2)))
    return rows


if __name__ == "__main__":
    raw, kernels = sys.argv[1], sys.argv[2]
    rows = mars(raw) + moon(raw, kernels)
    with open(os.path.join(HERE, "results", "sun_azimuth_sites.csv"), "w", newline="") as fo:
        w = csv.DictWriter(fo, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["site"], r["sun_azimuth_image"])
