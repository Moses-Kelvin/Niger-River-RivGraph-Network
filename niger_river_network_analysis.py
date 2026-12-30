# batch_rivgraph_analysis_revised.py
import os
import numpy as np
import pandas as pd
from rivgraph.classes import river
from rivgraph import im_utils

# ==============================
#  1. CONFIGURATION
# ==============================
SEGMENTS = [
    {
        "label": "Segment_1",
        "prefix": "ActiveChannel_Seg1_",
        "suffix": "_90m.tif",
        "folder": r"C:\Users\HP\Downloads\River Niger Research Datasets\Segment1_Clean_90m",
        "exit_sides": "WE",
    },
    {
        "label": "Segment_2",
        "prefix": "ActiveChannel_Seg2_",
        "suffix": "_90m.tif",
        "folder": r"C:\Users\HP\Downloads\River Niger Research Datasets\Segment2_Clean_90m",
        "exit_sides": "WE",
    },
]

RESULTS_ROOT = r"C:\Users\HP\Downloads\River Niger Research Datasets\RivGraph_Results_Revised"
os.makedirs(RESULTS_ROOT, exist_ok=True)

YEARS = list(range(2001, 2026, 2))  # 2001, 2003, ..., 2025
PIXEL_SIZE = 30.0  # metres per pixel (EPSG:32631)


# ==============================
#  2. HELPER FUNCTION
# ==============================
def process_mask(mask_path, seg_label, year, exit_sides, results_folder):
    """Run RivGraph on a cleaned 90m binary mask and return topological metrics."""
    name = f"{seg_label}_{year}"
    riv = river(name, mask_path, results_folder, exit_sides=exit_sides, verbose=False)

    # Keep only the contiguous main river channel (preserves real mid-channel islands/bars)
    mask_main = im_utils.largest_blobs(riv.Imask > 0, nlargest=1, action="keep")
    riv.Imask = mask_main.astype(int)

    # Skeletonize and build topological link-node graph
    riv.skeletonize()
    riv.compute_network()
    riv.prune_network()
    riv.compute_link_width_and_length()

    # Extract link and node metrics
    num_links = int(len(riv.links["id"]))
    num_nodes = int(len(riv.nodes["id"]))
    link_lengths = np.asarray(riv.links["len_adj"], dtype=float)
    link_widths = np.asarray(riv.links["wid_adj"], dtype=float)

    total_length_m = float(np.sum(link_lengths)) if len(link_lengths) > 0 else np.nan
    mean_width_all_m = float(np.nanmean(link_widths)) if len(link_widths) > 0 else np.nan
    std_width_all_m = float(np.nanstd(link_widths)) if len(link_widths) > 0 else np.nan

    if len(link_lengths) > 0:
        main_idx = int(np.argmax(link_lengths))
        longest_link_width_m = float(link_widths[main_idx])
        longest_link_length_m = float(link_lengths[main_idx])
    else:
        longest_link_width_m = np.nan
        longest_link_length_m = np.nan

    # True Euclidean centerline (thalweg) length & straight inlet-to-outlet valley length
    riv.compute_centerline()
    cl_y = np.asarray(riv.centerline[0], dtype=float)
    cl_x = np.asarray(riv.centerline[1], dtype=float)

    if len(cl_x) >= 2:
    # riv.centerline is already in UTM metres (the GeoTIFF is georeferenced in EPSG:32631)
       step_dist_m = np.hypot(np.diff(cl_x), np.diff(cl_y))
       thalweg_length_m = float(np.sum(step_dist_m))
       valley_length_m = float(np.hypot(cl_x[-1] - cl_x[0], cl_y[-1] - cl_y[0]))
    else:
       thalweg_length_m = np.nan
       valley_length_m = np.nan

    # Secondary channel length & proportion (total network length minus primary thalweg)
    secondary_length_m = max(0.0, total_length_m - thalweg_length_m) if np.isfinite(total_length_m) and np.isfinite(thalweg_length_m) else np.nan
    secondary_pct = (secondary_length_m / total_length_m) * 100.0 if (np.isfinite(secondary_length_m) and total_length_m > 0) else np.nan

    # Total braiding index (total network length / straight valley length) & branching intensity
    total_braiding_index = total_length_m / valley_length_m if (np.isfinite(total_length_m) and valley_length_m > 0) else np.nan
    branching_intensity = num_links / num_nodes if num_nodes > 0 else np.nan

    # Active-channel area & network link density (links per km^2)
    mask_area_px = int(np.sum(riv.Imask > 0))
    active_area_km2 = mask_area_px * (PIXEL_SIZE ** 2) / 1e6
    link_density_km2 = num_links / active_area_km2 if active_area_km2 > 0 else np.nan

    return {
        "segment": seg_label,
        "year": year,
        "num_links": num_links,
        "num_nodes": num_nodes,
        "branching_intensity": round(branching_intensity, 3),
        "total_length_m": round(total_length_m, 1),
        "thalweg_length_m": round(thalweg_length_m, 1),
        "secondary_length_m": round(secondary_length_m, 1),
        "secondary_pct": round(secondary_pct, 2),
        "mean_link_width_m": round(mean_width_all_m, 1),
        "std_link_width_m": round(std_width_all_m, 1),
        "longest_link_width_m": round(longest_link_width_m, 1),
        "longest_link_length_m": round(longest_link_length_m, 1),
        "total_braiding_index": round(total_braiding_index, 4),
        "link_density_per_km2": round(link_density_km2, 3),
        "active_area_km2": round(active_area_km2, 3),
    }


# ==============================
#  3. MAIN EXECUTION LOOP
# ==============================
all_results = []

for seg_cfg in SEGMENTS:
    seg_label = seg_cfg["label"]
    for yr in YEARS:
        fname = f"{seg_cfg['prefix']}{yr}{seg_cfg['suffix']}"
        mask_file = os.path.join(seg_cfg["folder"], fname)
        if not os.path.isfile(mask_file):
            print(f"Skipping {mask_file} (file not found)")
            continue

        print(f"Processing {seg_label} {yr}...")
        results_sub = os.path.join(RESULTS_ROOT, f"{seg_label}_{yr}")
        os.makedirs(results_sub, exist_ok=True)

        try:
            metrics = process_mask(mask_file, seg_label, yr, seg_cfg["exit_sides"], results_sub)
            all_results.append(metrics)
            print(
                f"{seg_label} {yr}: links={metrics['num_links']}, nodes={metrics['num_nodes']}, "
                f"total_len={metrics['total_length_m']:.0f} m, thalweg={metrics['thalweg_length_m']:.0f} m, "
                f"mean_wid={metrics['mean_link_width_m']:.1f} m"
            )
        except Exception as e:
            print(f"Error on {seg_label} {yr}: {e}")

# ==============================
#  4. SAVE MASTER CSV & PRINT SUMMARY
# ==============================
if all_results:
    df_all = pd.DataFrame(all_results)
    master_csv = os.path.join(RESULTS_ROOT, "niger_rivgraph_network_metrics_2001_2025.csv")
    df_all.to_csv(master_csv, index=False)
    print("\n=== RIVGRAPH NETWORK SUMMARY (2001–2025) ===")
    print(df_all.to_string(index=False))
    print(f"\nMaster CSV saved to: {master_csv}")
else:
    print("No results generated. Check folder paths and filenames.")
