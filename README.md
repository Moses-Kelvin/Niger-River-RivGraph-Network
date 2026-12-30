# RivGraph Network Analysis of the Niger River

## Overview

This repository component contains a Python script for extracting and analysing river-network topology and geometry from multi-year binary active-channel masks using the **RivGraph** package.

The workflow examines the active-channel networks of two segments along the Kainji–Jebba reach of the River Niger, Nigeria. It processes biennial channel masks from 2001 to 2025 and calculates network metrics describing channel connectivity, link geometry, channel width, braiding characteristics and network density.

The analysis uses cleaned 90 m active-channel buffer masks derived from satellite imagery. The largest contiguous channel component is retained before network extraction to reduce the influence of disconnected off-channel features while preserving connected mid-channel islands and bars.

Both study segments are processed automatically, and the resulting measurements are combined into a master CSV file for subsequent analysis.

---

## Author

**Kelvin Akhere Moses**  
Geomatics Graduate, University of Benin, Nigeria.

---

## Study Area and Input Data

The analysis covers two segments of the River Niger:

- Segment 1
- Segment 2

### Input data characteristics

| Property | Description |
|---|---|
| Input format | GeoTIFF (`.tif`) |
| Raster type | Binary active-channel masks |
| Spatial resolution | 30 m |
| Coordinate reference system | WGS 84 / UTM Zone 31N (EPSG:32631) |
| Channel value | 1 |
| Background value | 0 |
| Buffer configuration | 90 m |
| Temporal coverage | 2001–2025 |
| Temporal interval | Biennial |

The script processes the following observation years:

$$
Y=\{2001,2003,2005,\ldots,2025\}
$$

---

## Script

### `batch_rivgraph_analysis_revised.py`

This is the main Python script for batch processing the cleaned active-channel masks using RivGraph.

It automatically iterates through both river segments and all 13 observation years, processes each available GeoTIFF, extracts network metrics and exports the combined results.

### Main processing steps

**1. Input configuration**

The script defines the two study segments, their input folders, filename prefixes, filename suffixes and river exit directions.

**2. Mask loading and main-channel isolation**

Each available GeoTIFF is loaded through RivGraph. The largest connected component is retained using:

```python
mask_main = im_utils.largest_blobs(
    riv.Imask > 0,
    nlargest=1,
    action="keep"
)
```

This operation retains the largest connected channel component before network extraction.

**3. Network extraction**

The RivGraph processing sequence consists of:

```python
riv.skeletonize()
riv.compute_network()
riv.prune_network()
riv.compute_link_width_and_length()
```

These operations generate the channel-network representation and calculate link and node properties.

**4. Network metrics extraction**

The script extracts the number of links and nodes, adjusted link lengths and adjusted link widths.

**5. Centreline and valley-length calculations**

The RivGraph centreline is used to calculate the primary thalweg length and straight inlet-to-outlet valley length using Euclidean distances between consecutive centreline coordinates.

**6. Braiding and branching metrics**

Secondary channel length, secondary channel proportion, total braiding index and branching intensity are calculated from the extracted network measurements.

**7. Active-channel area and link density**

The number of active pixels is converted to square kilometres using the 30 m pixel resolution. Network link density is then calculated as the number of links per square kilometre.

**8. Batch processing and export**

The script processes all available masks and combines successful results from both segments into one master CSV file.

---

## Network Metrics

The script calculates the following parameters.

| Metric | Description |
|---|---|
| Number of links | Total number of extracted network links |
| Number of nodes | Total number of extracted network nodes |
| Branching intensity | Ratio of network links to network nodes |
| Total network length | Sum of adjusted lengths of all network links |
| Thalweg length | Euclidean length of the extracted primary centreline |
| Secondary channel length | Difference between total network length and thalweg length, constrained to non-negative values |
| Secondary channel proportion | Percentage of total network length represented by secondary channels |
| Mean link width | Mean adjusted width of the extracted network links |
| Link-width standard deviation | Standard deviation of adjusted link widths |
| Longest-link width | Width associated with the longest network link |
| Longest-link length | Length of the longest network link |
| Total braiding index | Ratio of total network length to straight valley length |
| Link density | Number of network links per square kilometre |
| Active-channel area | Total area occupied by the retained binary channel mask |

### Mathematical Formulation of Network Metrics

The principal network metrics are calculated as follows:

$$
\begin{aligned}
BI &= \frac{N_L}{N_N}
&& \text{(Branching intensity)}\\[8pt]
L_S &= \max(0,L_T-L_{\mathrm{thalweg}})
&& \text{(Secondary channel length)}\\[8pt]
P_S &= \frac{L_S}{L_T}\times100
&& \text{(Secondary channel proportion)}\\[8pt]
BI_T &= \frac{L_T}{L_V}
&& \text{(Total braiding index)}\\[8pt]
D_L &= \frac{N_L}{A_C}
&& \text{(Network link density)}\\[8pt]
A_C &= N_P\left(\frac{30\times30}{10^6}\right)
&& \text{(Active-channel area)}
\end{aligned}
$$

where:

| Symbol | Definition | Unit |
|---|---|---|
| \(BI\) | Branching intensity | Dimensionless |
| \(N_L\) | Number of network links | Count |
| \(N_N\) | Number of network nodes | Count |
| \(L_S\) | Secondary channel length | m |
| \(L_T\) | Total network length | m |
| \(L_{\mathrm{thalweg}}\) | Primary thalweg length | m |
| \(P_S\) | Secondary channel proportion | % |
| \(BI_T\) | Total braiding index | Dimensionless |
| \(L_V\) | Straight inlet-to-outlet valley length | m |
| \(D_L\) | Network link density | links/km² |
| \(A_C\) | Active-channel area | km² |
| \(N_P\) | Number of active pixels | Count |

The total network length is obtained by summing the adjusted lengths of all extracted links. The thalweg length represents the length of the extracted primary centreline, while the straight valley length is calculated as the Euclidean distance between its inlet and outlet coordinates.

---

## How to Run

### 1. Clone the repository

```bash
git clone https://github.com/Moses-Kelvin/Niger-River-RivGraph-Network.git
```

### 2. Install the required Python packages

The script requires RivGraph, NumPy and Pandas.

```bash
pip install rivgraph numpy pandas
```

### 3. Prepare the input masks

Place the cleaned 90 m GeoTIFF masks in their respective segment folders.

The expected naming convention is:

```text
ActiveChannel_Seg1_2001_90m.tif
ActiveChannel_Seg1_2003_90m.tif
ActiveChannel_Seg1_2005_90m.tif

ActiveChannel_Seg2_2001_90m.tif
ActiveChannel_Seg2_2003_90m.tif
ActiveChannel_Seg2_2005_90m.tif
```

Continue the naming sequence through 2025.

### 4. Configure the input and output directories

Update the `SEGMENTS` configuration and `RESULTS_ROOT` to match the directory structure on your computer.

For example:

```python
RESULTS_ROOT = r"path/to/RivGraph_Results_Revised"
```

Ensure that the segment folders and filenames correspond to the configured prefixes and suffixes.

### 5. Run the script

From the terminal:

```bash
python batch_rivgraph_analysis_revised.py
```

Alternatively, run the script from a Python IDE or Jupyter-compatible environment.

The script automatically processes both segments and all available biennial masks.

---

## Output

The script creates a results directory:

```text
RivGraph_Results_Revised/
```

Individual processing folders are created for each segment and observation year.

The main consolidated output is:

```text
niger_rivgraph_network_metrics_2001_2025.csv
```

This master CSV contains the successfully processed observations from both segments.

### Output fields

| Field | Description |
|---|---|
| `segment` | Study segment identifier |
| `year` | Observation year |
| `num_links` | Number of network links |
| `num_nodes` | Number of network nodes |
| `branching_intensity` | Links-to-nodes ratio |
| `total_length_m` | Total network length |
| `thalweg_length_m` | Primary centreline length |
| `secondary_length_m` | Secondary channel length |
| `secondary_pct` | Secondary channel proportion (%) |
| `mean_link_width_m` | Mean network link width |
| `std_link_width_m` | Standard deviation of link widths |
| `longest_link_width_m` | Width of the longest link |
| `longest_link_length_m` | Length of the longest link |
| `total_braiding_index` | Total network length divided by valley length |
| `link_density_per_km2` | Network links per square kilometre |
| `active_area_km2` | Retained active-channel area |

The script also prints processing messages and a consolidated results table in the Python terminal.

---

## Key Features

| Feature | Description |
|---|---|
| Batch processing | Automatically processes both river segments |
| Main-channel isolation | Retains the largest connected channel component |
| Network skeletonisation | Converts channel masks into network skeletons |
| Topological extraction | Extracts links and nodes using RivGraph |
| Link geometry | Calculates adjusted link lengths and widths |
| Centreline analysis | Calculates thalweg and straight valley lengths |
| Braiding assessment | Calculates secondary channel contribution and total braiding index |
| Branching assessment | Calculates branching intensity |
| Network density | Calculates links per square kilometre |
| Temporal analysis | Processes biennial observations from 2001 to 2025 |
| Consolidated export | Combines successful results into a master CSV |

---

## Important Notes

- The input masks must be binary GeoTIFFs with the expected naming convention.
- Both segments are configured with west-to-east (`WE`) exit directions.
- The analysis uses a 30 m pixel size for active-channel area calculations.
- The largest connected component is retained before RivGraph network extraction.
- The script skips missing input files and continues processing the remaining observations.
- Errors encountered during individual mask processing are printed, allowing other observations to continue.
- The master CSV contains successfully processed observations; missing or failed observations are not automatically represented as completed records.
- Input and output directory paths must be updated before running the script.

---

## Related Workflow

This RivGraph analysis forms part of the broader River Niger morphodynamics project.

The repository also contains MATLAB-based RivMAP scripts for centreline geometry, channel-width analysis, migration, erosion, accretion and buffer sensitivity assessment.

Together, the RivMAP and RivGraph workflows provide complementary measurements of river planform geometry and channel-network topology.

---

## References

Schwenk J, Hariharan J. RivGraph: automatic extraction and analysis of river and delta channel network topology. *J Open Source Softw.* 2021;6(59):2952. https://doi.org/10.21105/joss.02952

---

## License

This code is provided for academic and research purposes. Users should acknowledge the RivGraph developers and cite relevant software and methodological publications when using the package.

---

## Contact

**Kelvin Akhere Moses**  
Email: moseskelvin683@gmail.com

GitHub: [Moses-Kelvin](https://github.com/Moses-Kelvin)