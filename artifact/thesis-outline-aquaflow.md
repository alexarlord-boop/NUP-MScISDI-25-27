# Thesis Outline: AquaFlow
**Working Title:** AquaFlow: Reinforcement Learning-Based Optimisation of Stormwater Capture Efficiency in Semi-Arid Dam Catchments — A Digital Twin Approach for the Paphos Region, Cyprus

**Programme:** MSc in Information Systems and Digital Innovation — Neapolis University Pafos  
**Candidate:** Aleksandr Petrunin  
**Date:** March 21, 2026 | **Status:** Outline v0.1

---

## Core Positioning

**Problem:** Cyprus captures an estimated 15–22% of available stormwater runoff during flash-flood events despite a critical and worsening dam storage deficit (Paphos district: 23% capacity as of March 2026), because hydraulic infrastructure operates on manual or fixed-schedule gate logic with no real-time sensing, predictive modelling, or adaptive control.

**Gap:** No existing approach combines a physically-grounded digital twin of a semi-arid dam catchment with a Reinforcement Learning (RL) agent trained to learn optimal gate schedules from simulated storm events. Existing hydraulic tools (HEC-RAS, MIKE 21, OpenFlows) model physics accurately but provide no intelligent decision layer; existing RL-for-water literature addresses irrigation networks and urban drainage, not storm-event capture maximisation in low-annual-rainfall, high-intensity regimes.

**Contribution:** AquaFlow — an end-to-end pipeline that ingests official WDD 3rd River Basin Management Plan (RBMP) spatial layers via WFS, constructs a directed graph of the ephemeral river network using NetworkX, couples it with a pyswmm hydraulic simulation calibrated against WDD Monitoring Sites flow records, and trains a PPO agent to learn gate-scheduling policies that demonstrably increase modelled capture efficiency relative to static and rule-based baselines. By grounding every model component in legally authoritative EU WFD datasets, AquaFlow produces results directly comparable to — and expressible as critiques of — current RBMP management practice, constituting a policy-relevant computational contribution for semi-arid Mediterranean water systems.

---

## Research Questions

**Core Question:** Can a decentralised Reinforcement Learning agent, trained entirely on WDD 3rd RBMP spatial and monitoring data, outperform current manual dam management in capturing flash runoff from ephemeral rivers in the Paphos basin — and if so, by how much, expressed in MCM and €?

**RQ1 (Problem Characterisation):** What are the dominant hydraulic, pedological, and operational factors — including antecedent soil moisture deficit, siltation-driven bypass, and manual gate latency — that cause stormwater to bypass or evade capture in the Asprokremmos dam catchment during short-duration, high-intensity rainfall events?

**RQ2 (Design — Digital Twin):** How can a physically-grounded digital twin of the Ezousa basin be constructed using publicly available DEM data, satellite-derived soil moisture, and historical rainfall records, and what level of hydraulic fidelity (runoff volume, peak flow timing) is achievable against historical dam inflow records without proprietary sensor calibration?

**RQ3 (Design — RL Agent):** How can a Reinforcement Learning agent be designed and trained within the digital twin environment to optimise virtual gate schedules so as to maximise water volume directed to the reservoir while simultaneously minimising siltation risk (turbidity-proxy threshold) and downstream flood exposure?

**RQ4 (Boundary):** At what level of rainfall-event irregularity, soil-moisture data sparsity, or hydraulic model uncertainty does the RL-driven approach fail to outperform static and rule-based scheduling baselines, and what fallback mechanisms preserve operationally safe behaviour under degraded data conditions?

---

## Philosophical and Methodological Position

| Dimension | Choice | Justification |
|---|---|---|
| **Ontology** | Critical Realism | The stormwater capture deficit is a real physical and systemic phenomenon independent of observation; hydraulic and soil properties have objective causal powers |
| **Epistemology** | Pragmatism | The artefact is evaluated by whether it produces measurable improvement in modelled capture efficiency — a quantifiable, externally verifiable outcome |
| **Methodology** | Design Science Research (Hevner et al., 2004; Peffers et al., 2007) | The primary research output is the AquaFlow artefact (the digital twin + RL agent); DSR formalises its design, build, and evaluation cycle |
| **Strategy** | Simulation Experiment + Prototype | Controlled experiments against historical dam records; prototype demonstrated on the Asprokremmos catchment |
| **Data** | Mixed: hydraulic simulation metrics (quant) + domain-expert validation of twin fidelity (qual) | Triangulation of modelled and observed dam inflow data |

**DSR Cycle:**
1. Problem Identification → quantified via historical dam records, Water Development Department (WDD) reports, and Copernicus satellite hydrology datasets
2. Define Objectives → RQ1–4 above; target: ≥10pp improvement in simulated annual capture rate vs. static baseline
3. Design & Develop → AquaFlow pipeline: terrain analysis → hydraulic model → RL environment → agent training (Chapter 4)
4. Demonstrate → Historical storm event replay on digital twin; agent policy visualised on Paphos catchment map (Chapter 5)
5. Evaluate → Capture efficiency vs. baselines; fidelity vs. historical inflow records; failure-mode analysis (Chapter 6)
6. Communicate → Thesis + open-source simulation environment (compatible with Stable Baselines3 / Gymnasium)

---

## Chapter Structure

---

### Chapter 1 — Introduction

**1.1 The Problem: Smart Rain in a Dumb Catchment**
- Cyprus water crisis 2026: total island dam storage ~22%; Paphos district (Asprokremmos, Kannaviou, Evretou) at 23% as of March 2026, down from historical averages of 55–65%
- Desalination dependency: >70% of Cyprus drinking water from desalination in 2026 at ~€1.00/m³ vs. ~€0.25/m³ from dam storage
- The paradox: flash-storm events in January–March 2026 delivered near-average seasonal rainfall yet dam levels rose by only ~14 percentage points
- Root cause: static, manually-operated infrastructure unable to capture short-duration peak flows; estimated 65–80% of storm runoff reaches the sea uncaptured (WDD unpublished estimates; Gemini-cited contextual data, 2026)
- Cost framing: if an additional 10 MCM/year can be captured in Paphos alone, this substitutes ~€10M in annual desalination expenditure — well within the amortisation budget for software-defined optimisation

**1.2 Why Existing Approaches Are Insufficient**
- Hydraulic engineering: well-understood physics models exist but produce no decision output — an engineer still has to read the chart and turn a valve
- Manual gate logic: operators use fixed time-of-day schedules or call-in decisions; latency between storm onset and gate action is measured in hours, during which peak flow passes
- Siltation bypass: high-turbidity first-flush discharge is correctly bypassed to protect treatment plants, but the bypass window is estimated by eye, not by sensor; clean water following the first flush is often also discarded
- Aquifer recharge: Managed Aquifer Recharge (MAR) is technically feasible along the Ezousa riverbed but requires real-time routing decisions that no current infrastructure supports

**1.3 The Structural Gap**
- Hydraulic simulation tools (HEC-RAS, MIKE 21, SWMM) are well-established but generate no control outputs — they are forward-simulation, not decision-optimisation tools
- RL-for-water literature addresses irrigation scheduling and urban stormwater drainage; no published work applies RL to storm-event capture maximisation in semi-arid reservoir catchments
- No digital twin of a Cypriot dam catchment exists in the open literature; WDD datasets are partially public but have never been used to construct a simulation environment for policy learning

**1.4 Research Questions** (as above)

**1.5 Contribution**
- AquaFlow digital twin: first open, reproducible simulation environment of a Mediterranean semi-arid dam catchment for RL-based policy learning
- AquaFlow RL agent: a trained gate-scheduling policy demonstrating measurable capture efficiency improvement under diverse storm scenarios
- Fidelity characterisation: quantified accuracy of the digital twin against 10 years of WDD historical dam inflow records — establishing a baseline for future Cypriot hydrology research
- Failure taxonomy: documented boundary conditions under which RL-based gate control degrades and rule-based fallback is preferable
- Open-source release: Gymnasium-compatible environment for semi-arid catchment simulation, enabling replication in other Mediterranean contexts (southern Spain, Jordan, Israel)

**1.6 Thesis Structure**

---

### Chapter 2 — Literature Review

**2.1 Semi-Arid Hydrology and Stormwater Capture**

*2.1.1 Rainfall-runoff dynamics in Mediterranean climates*
- Pilgrim et al. (1988): semi-arid rainfall-runoff — high variability, high antecedent soil moisture dependency
- Wheater et al. (2008): arid and semi-arid hydrology — event-based runoff, ephemeral channels, infiltration-excess overland flow dominant
- Bonacci et al. (2015): Mediterranean island hydrology — rapid catchment response, dam siltation rates
- Key property: time-of-concentration in Cypriot mountain catchments measured in minutes to hours — control decisions must match this timescale

*2.1.2 Siltation and first-flush bypass*
- Bertrand-Krajewski et al. (1998): first-flush phenomenon — disproportionate pollutant and sediment load in first 20–30% of runoff volume
- Cyprus-specific: Asprokremmos dam has lost an estimated 15% of original storage to siltation since 1982 commissioning (WDD Annual Reports)
- Current bypass is binary and manually triggered; no published protocol for real-time turbidity-based gate logic in Cyprus

*2.1.3 Managed Aquifer Recharge (MAR) in semi-arid regions*
- Dillion (2005): MAR taxonomy — recharge dams, induced bank filtration, injection wells
- Scanlon et al. (2016): aquifer storage efficiency vs. surface reservoir in arid regions — MAR eliminates ~1.5–2.0 m/year evaporation loss
- Ezousa valley suitability: alluvial deposits, high permeability — identified by Geological Survey of Cyprus as MAR-candidate zone (GSC Report 2019)

**2.2 Hydraulic Simulation Tools**

*2.2.1 HEC-RAS and 2D flood modelling*
- Brunner (2016): HEC-RAS 5.0 — 2D shallow-water equations for floodplain routing
- Patel et al. (2017): HEC-RAS for semi-arid wadis — validation methodology, calibration parameters
- RAS Commander / hec-ras Python bindings: programmatic control of HEC-RAS batch scenarios (relevant for digital twin construction)

*2.2.2 SWMM and urban stormwater*
- Rossman (2010): EPA SWMM 5 — subcatchment-based rainfall-runoff; excellent for routing through channel networks
- pyswmm: Python API for SWMM — enables real-time model stepping, suitable as RL environment backend
- Limitation: SWMM's infiltration models (Green-Ampt, Horton) are well-calibrated for urban surfaces but less so for mountain forest catchments

*2.2.3 Digital twins in water management*
- Grieves & Vickers (2017): digital twin concept — bi-directional live synchronisation between physical and virtual system
- Pedersen et al. (2022): digital twin for water distribution networks — pressure management, leak detection
- Jafari et al. (2023): digital twin for urban flood management — real-time state estimation
- Gap: no published digital twin of a reservoir catchment for storm-event capture optimisation

**2.3 Reinforcement Learning for Water Systems**

*2.3.1 RL for irrigation and water allocation*
- Yaeger et al. (2022): RL for multi-reservoir operation — Q-learning for inter-basin transfers
- Draper et al. (2003): optimal operation of reservoir systems — dynamic programming baseline
- Xu et al. (2021): deep RL for irrigation scheduling — PPO outperforms rule-based systems by 18% water saving

*2.3.2 RL for urban stormwater control*
- Sadler et al. (2019): real-time control of stormwater systems using RL — first demonstration of RL-based gate control in a combined sewer system
- Mullapudi et al. (2020): deep RL for stormwater control — multi-objective reward (flood reduction + water reuse); uses pyswmm as simulation backend
- Bowes et al. (2021): RL for stormwater management — transfer learning across different catchment sizes

*2.3.3 Gaps relative to AquaFlow*
- All RL-for-water work targets urban drainage or inter-basin allocation; no study targets stormwater capture maximisation in a semi-arid reservoir catchment
- No existing Gymnasium-compatible environment models a semi-arid river basin for RL training
- Turbidity (siltation-proxy) has not been incorporated as an RL reward/constraint in gate-scheduling literature

**2.4 Remote Sensing and GIS for Catchment Modelling**

*2.4.1 Digital Elevation Models for Cyprus*
- Copernicus DEM (GLO-30): 30 m resolution globally — sufficient for catchment delineation and slope analysis
- EU-DEM v1.1: 25 m resolution for Europe — available for Cyprus via Geoportal.gov.cy
- WhiteboxTools (Lindsay, 2016): DEM hydrological conditioning — depression filling, flow direction, stream network extraction
- LiDAR: Cyprus Cadastre holds LiDAR-derived 1 m DTM for Limassol and Paphos districts (restricted but accessible for academic use via formal request)

*2.4.2 Satellite soil moisture*
- ESA CCI Soil Moisture: daily, 0.25° resolution — key input for antecedent moisture conditions
- Sentinel-1 SAR: C-band backscatter proxy for surface soil moisture, 10 m resolution, 6-day repeat
- SMAP (NASA): L-band, 9 km resolution, but daily — useful for calibrating the ESA CCI product

*2.4.3 Meteorological data for Cyprus*
- Cyprus Department of Meteorology: hourly rain gauge records at Paphos airport, Polis Chrysochous, Prodromos stations — publicly downloadable
- ERA5 reanalysis: 0.25° hourly, 1940–present — gap-filling for station-sparse mountain areas

**2.5 Theoretical Gap Summary**

| Research stream | What it solves | What it leaves open |
|---|---|---|
| Semi-arid hydrology | Physics of runoff in dry climates | No decision optimisation under real-time constraints |
| Hydraulic simulation tools (HEC-RAS, SWMM) | Forward physics simulation | No autonomous control output; no RL interface |
| MAR and water capture engineering | Storage efficiency via underground recharge | No real-time routing decision intelligence |
| Digital twins (water networks) | Synchronised virtual operating model | Not applied to semi-arid reservoir catchments |
| RL for water systems | Adaptive scheduling in irrigation and urban drainage | No semi-arid capture maximisation; no turbidity constraint |
| Remote sensing / GIS | Catchment delineation and data inputs | No integration into RL training environment |

**AquaFlow occupies the intersection of hydraulic simulation, GIS-derived catchment modelling, and RL-based gate scheduling — a combination with no direct prior art for semi-arid Mediterranean reservoir systems.**

---

### Chapter 3 — Methodology

**3.1 Research Philosophy**
- Pragmatist epistemology: the artefact is judged by measurable improvement in simulated capture efficiency against historical inflow baselines
- Critical realist ontology: the physics of water flow in the Ezousa catchment is a real, structured phenomenon causally independent of the model that represents it
- Alignment with DSR: the primary output is the designed artefact (digital twin + RL agent), not a new theory

**3.2 Design Science Research Framework**
- Hevner et al. (2004) seven DSR guidelines: applied throughout — problem relevance established via WDD data; design evaluation via simulation experiments; artefact communicated as open-source tool
- Peffers et al. (2007) DSRM process model: mapped to thesis chapters as in Section above

**3.3 Research Scope and Boundaries**
- In scope: Asprokremmos and Kannaviou dam catchments as delineated by WDD `watersheds_subdivisions` and `watersheds_main` WFS layers; ephemeral river network derived from `Ephemeral Rivers 3rd RBMP`; storm events October–March (wet season); gate scheduling at virtual control points placed at topological junctions in the directed river graph; WDD `Monitoring Sites 3rd RBMP` as observation nodes; `Mapfloods_20year` and `Mapfloods_100year` as hard safety constraints; `KYE_Irrigation_boundaries` for downstream economic quantification; `Ground Water Bodies 3rd RBMP` for MAR action space extension
- Out of scope: full groundwater calibration; desalination system integration; physical sensor installation; real infrastructure control; cross-basin inter-district allocation policy

**3.4 Evaluation Design**

*Experiment 1 — Digital Twin Fidelity:*
- Dataset: WDD `Monitoring Sites 3rd RBMP` (WFS-pulled flow observation records at gauge points within the Asprokremmos/Kannaviou catchments); ERA5 hourly rainfall; ESA CCI daily soil moisture
- Method: the NetworkX DAG assigns each Monitoring Site node a simulated flow time series from pyswmm; compare simulated flow at each monitoring node against observed WDD gauge records for the 2015–2025 historical period
- Metric: Nash-Sutcliffe Efficiency (NSE) per monitoring node, Peak Flow Error (%), RMSE-V
- Target threshold: NSE ≥ 0.65 at the primary dam inlet node; ≥ 0.55 at tributary monitoring nodes (acceptable for semi-arid ungauged reaches per WMO guidelines)
- Baseline: lumped conceptual HBV model using the same ERA5 rainfall input

*Experiment 2 — RL Agent Capture Efficiency:*
- Dataset: 50 synthetic storm scenarios generated by perturbing historical events (rainfall intensity ×0.5–×2.0, duration ×0.5–×2.0, antecedent soil moisture low/medium/high)
- Conditions: (A) Static gate (always open), (B) Rule-based gate (first-flush bypass, open after 30 min), (C) AquaFlow RL agent
- Metric: Capture Efficiency (CE%) = volume reaching reservoir / total catchment runoff; Siltation Penalty (SP) = proportion of gate-open minutes with turbidity proxy above threshold; Flood Risk Score (FR) = downstream peak discharge normalised to bankfull discharge
- Hypothesis: AquaFlow CE ≥ static baseline + 10pp; SP and FR maintained within acceptable bounds

*Experiment 3 — Robustness Under Data Degradation:*
- Scenario: simulate sensor failure or data gaps by replacing real-time soil moisture and rainfall inputs with degraded proxies (ERA5 only, no gauge correction; climatological average antecedent moisture instead of satellite-observed)
- Metric: CE% degradation curve vs. input data quality score
- Hypothesis: AquaFlow maintains ≥ 70% of full-data CE improvement when operating on ERA5-only inputs; a rule-based fallback is triggered below a defined uncertainty threshold

**3.5 Artefact Evaluation Criteria**

| Criterion | Measure | Target |
|---|---|---|
| Hydraulic fidelity | NSE vs. WDD historical records | ≥ 0.65 |
| Capture efficiency | CE% improvement vs. static gate | ≥ 10 percentage points |
| Siltation safety | Gate-open minutes above turbidity proxy threshold | ≤ 5% of total gate-open time |
| Flood safety | Downstream peak discharge normalised to bankfull | < 1.0 in ≥ 95% of simulated scenarios |
| Data robustness | CE under ERA5-only input vs. full-data CE | ≥ 70% retained |

**3.6 Ethics and Data Access**
- All primary spatial datasets are openly published under EU Water Framework Directive disclosure obligations and accessed programmatically via OWSLib WFS/FeatureServer calls — no formal data-sharing requests required for model construction
- WDD WFS endpoint: `https://geoportal.gov.cy/arcgis/rest/services/WDD/` — layers consumed: `watersheds_subdivisions`, `watersheds_main`, `Ephemeral Rivers 3rd RBMP`, `Lakes_Dams_Coastal_WBs_3rd_RBMP`, `Monitoring_Sites_3rd_RBMP`, `Mapfloods_20year`, `Mapfloods_100year`, `KYE_Irrigation_boundaries`, `Ground_Water_Bodies_3rd_RBMP`
- ERA5 and ESA CCI accessed via public Copernicus CDS API; Sentinel-1 via Copernicus Dataspace
- No personal or sensitive data involved
- AquaFlow gate outputs are never connected to physical actuators; safety risk is zero
- Open-source release: MIT licence; all WFS data-ingestion scripts documented for reproducibility

---

### Chapter 4 — System Design: AquaFlow

**4.1 Architecture Overview**

```
[WFS Data Ingestion]                    ← OWSLib + requests
   - WDD Ephemeral Rivers 3rd RBMP      → river network geometries
   - WDD watersheds_subdivisions        → catchment boundary polygons
   - WDD Monitoring Sites 3rd RBMP      → observation node locations
   - WDD Mapfloods_20year/100year       → flood-zone constraint polygons
   - WDD Lakes_Dams_Coastal_WBs        → reservoir geometry + stage-area
   - WDD KYE_Irrigation_boundaries     → downstream demand map
   - WDD Ground Water Bodies           → MAR-candidate zone polygons
        ↓
[Elevation + Climate Ingestion]
   - Copernicus GLO-30 DEM (30m)
   - ERA5 hourly rainfall (CDS API)
   - ESA CCI Soil Moisture (0.25°, daily)
   - Sentinel-1 SAR (soil moisture proxy, 10m)
        ↓
[Topological Graph Construction]        ← NetworkX
   - Overlay DEM slope on ephemeral river line segments
   - Snap Monitoring Sites to nearest river node (observation nodes)
   - Intersect river edges with flood_20year polygons → candidate gate nodes
   - Build directed acyclic graph: Node = junction/gate/monitoring point;
     Edge = river segment weighted by slope, channel width (from DEM), flood class
        ↓
[Hydraulic Model Core]                  ← pyswmm (EPA SWMM 5)
   - SWMM topology generated programmatically from NetworkX DAG
     (subcatchments, conduits, junctions all derived from WDD graph — not hand-built)
   - Green-Ampt infiltration per subcatchment; kinematic wave channel routing
   - Gate objects at candidate gate nodes (flood-zone intersection points)
   - Reservoir storage node geometry from WDD Lakes_Dams layer
        ↓
[State Estimator]                       ← runs every 15-min timestep
   - ASM per subcatchment (ESA CCI / Sentinel-1 fusion)
   - Turbidity proxy at each gate node
   - Flow rate at each Monitoring Site node (pyswmm conduit output)
        ↓
[Gymnasium RL Environment]              ← custom Env wrapping pyswmm
   - Observation nodes = WDD Monitoring Sites (not arbitrary sub-catchment indices)
   - Action nodes = gate positions derived from flood-zone topology
   - Reward: ΔV_store − α × P_silt − β × P_flood − γ × |Δa|
        ↓
[RL Agent]                              ← Stable Baselines3 PPO / SAC
   - 500K timesteps; 40 synthetic + historical storm scenarios
        ↓
[Output + Economic Quantification]
   - Gate schedule time series
   - CE% improvement expressed as MCM/year
   - Economic impact: MCM × (€1.00/m³ desalination − €0.25/m³ dam water)
     overlaid on KYE_Irrigation_boundaries → irrigated hectares sustained
```

**4.2 WFS Data Ingestion and Graph Construction**

*WFS ingestion (OWSLib):*
All WDD spatial layers are fetched programmatically from the Cyprus Geoportal WFS/FeatureServer endpoint. Example for ephemeral rivers:
```python
import geopandas as gpd, requests

wfs_url = "https://geoportal.gov.cy/arcgis/rest/services/WDD/WDD_Data/FeatureServer/14/query"
rivers_gdf = gpd.read_file(
    requests.get(wfs_url, params={'where': '1=1', 'outFields': '*', 'f': 'geojson'}).text
)
```
The same pattern is applied for each of the 9 WDD layers. All layers are reprojected to EPSG:25836 (ETRS89 / UTM zone 36N) for consistent coordinate arithmetic with the Copernicus DEM.

*NetworkX DAG construction:*
1. Snap river line endpoints to junctions → NetworkX `DiGraph` nodes
2. Assign edge weights: `slope` (from DEM 30m raster at each segment centroid), `channel_capacity` (estimated from DEM contributing area via Manning's approximation)
3. Snap `Monitoring Sites` to nearest river node → these become **observation nodes** in the RL state vector
4. Overlay river edges on `Mapfloods_20year` polygon → intersection points become **candidate gate nodes** (locations where a virtual gate modulates flow before it enters a flood-risk zone)
   ```python
   gate_candidates = gpd.overlay(river_edges_gdf, flood_20yr_gdf, how='intersection')
   ```
5. Validate derived catchment against WDD `watersheds_subdivisions` polygon area (target: ≤5% area error)

*SWMM topology derivation:*
The SWMM `.inp` file is generated programmatically from the NetworkX DAG — subcatchments, conduits, junctions, and gate objects are written by a Python script, not manually configured. This is a core CS contribution: the hydraulic model topology is a deterministic function of the official WDD river network graph, not a hand-built artefact.

**4.3 State Estimator**
- Antecedent Soil Moisture Index (ASMI): exponential decay model between events, recharged by cumulative rainfall; initialised from ESA CCI / Sentinel-1 SAR fusion product
- Turbidity Proxy: `T_proxy = k × I^0.7 × S^1.2 × (1 − ASM)^0.5` where I = rainfall intensity (mm/hr), S = mean catchment slope, ASM = normalised 0–1; constants calibrated against general first-flush literature (Bertrand-Krajewski 1998) — not field-validated (acknowledged as model limitation)
- Flow estimation at control points: SWMM conduit outputs at each gate node

**4.4 Hydraulic Model Core**
- EPA SWMM 5: subcatchment-level rainfall-runoff with Green-Ampt infiltration; channel-routing via kinematic wave approximation
- Calibration: Manning's n and Green-Ampt parameters adjusted to minimise RMSE against WDD historical inflow records for 10 reference storm events (2015–2025)
- Gate objects: modelled as orifice elements with programmable coefficient — AquaFlow RL agent sets the opening fraction at each 15-minute timestep
- Reservoir: modelled as a storage node with stage-area curve from WDD bathymetric survey (2018 public report)

**4.5 Gymnasium RL Environment**

*Observation space (continuous, 26-dimensional):*

| Variable | Dimensions | Description |
|---|---|---|
| ASM per sub-catchment | 5 | Normalised 0–1 antecedent soil moisture |
| Turbidity proxy per control point | 5 | Normalised suspended sediment proxy |
| Upstream flow rate per control point | 5 | m³/s, normalised to channel capacity |
| Gate state per control point | 5 | Current open fraction 0–1 |
| Reservoir storage fraction | 1 | Current % of total capacity |
| Rainfall forecast (next 3 steps) | 3 × 1 | mm/15min per forecast horizon |
| Event elapsed time fraction | 1 | 0–1 across 48-hr episode window |

*Action space:* MultiDiscrete — 5 gates × 3 discrete levels (closed / 50% / fully open); discretised to reduce exploration complexity while maintaining operational realism

*Reward function:*
```
R_t = ΔV_store_t − α × P_silt_t − β × P_flood_t − γ × |Δa_t|
```
- ΔV_store_t: incremental reservoir volume gain (positive reward)
- P_silt_t: turbidity-proxy penalty when gate is open above threshold
- P_flood_t: downstream discharge penalty when > bankfull capacity
- |Δa_t|: gate oscillation penalty (operational stability term)
- α, β, γ: tuned via grid search on validation storm set

*Episode definition:* triggered by rainfall exceeding 5 mm/15 min; terminates 48 hours after rainfall ceases; reset initialises ASM, reservoir %, and channel state from historical or synthetic scenario

**4.6 RL Agent Training**
- Algorithm: PPO (Proximal Policy Optimisation) primary; SAC (Soft Actor-Critic) as comparison condition
- Architecture: shared-trunk MLP (3 × 256, ReLU activations); separate value and policy heads
- Training: 500K environment timesteps on 40 synthetic training scenarios; evaluated on 10 held-out scenarios
- Curriculum: training begins on moderate storm events (return period 5–10 years); hard events (return period 25–50 years) added at 250K steps
- Baseline comparisons trained identically: Static Gate agent (always fully open); Rule-Based agent (hardcoded 30-min turbidity bypass, then open)

**4.7 Visualisation and Output Layer**
- Gate schedule time series: per-gate open fraction plotted against upstream flow and reservoir level
- Animated catchment flow map: QGIS Python plugin rendering sub-catchment saturation, channel flow, and gate state per timestep
- Summary metrics dashboard: CE%, SP, FR per episode, aggregated across storm scenario set
- Export: gate schedule as CSV for potential integration with SCADA system (future work)

---

### Chapter 5 — Implementation and Demonstration

**5.1 Technology Stack**

| Component | Technology | Rationale |
|---|---|---|
| WFS/API ingestion | OWSLib + requests | Standards-compliant WFS/FeatureServer pull of all 9 WDD RBMP spatial layers |
| River network graph | NetworkX (DiGraph) | Directed acyclic graph of ephemeral river network; SWMM topology and gate placement derived programmatically |
| DEM processing | WhiteboxTools Python API | Open-source; best-in-class DEM hydrological conditioning; Python-native |
| Catchment GIS | GeoPandas + Rasterio | Standard geospatial stack; handles raster/vector interop |
| Hydraulic simulation | pyswmm (EPA SWMM 5) | Python-controlled SWMM; supports real-time gate stepping at sub-minute resolution |
| Soil moisture fusion | xarray + scipy | ERA5 and ESA CCI NetCDF processing; temporal interpolation |
| RL environment | Custom Gymnasium Env | Wraps pyswmm; standard interface for SB3 agents |
| RL agent | Stable Baselines3 (PPO, SAC) | Production-ready RL library; reproducible training; serialisable policies |
| Experiment tracking | MLflow | Hyperparameter logging, policy checkpoint management |
| Visualisation | QGIS Python console + Matplotlib | Catchment animation + metric charts |
| Dashboard | Streamlit | Lightweight demo for non-technical stakeholders |

**5.2 Data Sources and Access Plan**

| Dataset | Source | Access Method | Status |
|---|---|---|---|
| Ephemeral Rivers 3rd RBMP | WDD / Cyprus Geoportal WFS | OWSLib FeatureServer pull (free) | **Available** |
| watersheds_subdivisions / watersheds_main | WDD / Cyprus Geoportal WFS | OWSLib WFS (free) | **Available** |
| Lakes_Dams_Coastal_WBs 3rd RBMP | WDD / Cyprus Geoportal WFS | OWSLib WFS (free) | **Available** |
| Monitoring Sites 3rd RBMP | WDD / Cyprus Geoportal WFS | OWSLib WFS (free) | **Available** |
| Mapfloods_20year / Mapfloods_100year | WDD / Cyprus Geoportal WFS | OWSLib WFS (free) | **Available** |
| KYE_Irrigation_boundaries | WDD / Cyprus Geoportal WFS | OWSLib WFS (free) | **Available** |
| Ground Water Bodies 3rd RBMP | WDD / Cyprus Geoportal WFS | OWSLib WFS (free) | **Available** |
| EU-DEM 25m / GLO-30 30m | Copernicus Land Service | Direct download (free) | Available |
| ERA5 hourly rainfall | Copernicus CDS API | Python cdsapi (free) | Available |
| ESA CCI Soil Moisture | ESA CCI portal | Direct download (free) | Available |
| Sentinel-1 SAR | Copernicus Dataspace | Python API (free) | Available |
| Cyprus hourly rain gauge records | Dept of Meteorology | Formal academic request | Pending (optional — ERA5 fallback) |

**5.3 Demo Scenarios**

*Scenario A — January 2026 Storm Event (Historical):* Simulate the January 2026 rainfall sequence that raised Paphos dam levels from ~9% to ~14%; compare AquaFlow agent-controlled capture vs. recorded inflow under static gate assumption. Establishes real-world baseline.

*Scenario B — March 2026 Flash Flood (Historical):* Recent high-intensity event; turbidity bypass decision is the critical test. Demonstrates the siltation safety constraint in operation.

*Scenario C — Synthetic Extreme Event (50-year Return Period):* Stress test of RL agent under conditions outside training distribution. Tests fallback behaviour and rule-based override activation.

*Scenario D — Stakeholder Demo — WDD Paphos Office:* Streamlit dashboard showing animated gate schedule on a Paphos catchment background map; single slider input for "antecedent dryness level"; real-time CE% indicator. Intended for domain-expert validation of face validity.

**5.4 Open-Source Release Plan**
- Repository: GitHub, MIT licence, target ~March 2027 (thesis submission)
- Package: `aquaflow-env` — Gymnasium-compatible environment for semi-arid catchment RL, parameterisable for other basins
- Documentation: data preparation guide, SWMM model files for Asprokremmos, trained policy checkpoints, reproducibility README
- Reuse target: other Mediterranean / Middle East researchers (Jordan, Israel, Southern Spain face structurally identical problems)

---

### Chapter 6 — Evaluation

**6.1 Experiment 1 Results: Digital Twin Fidelity**
- Table: NSE, peak-flow error, RMSE-V per historical storm event (2015–2025 reference set, n=10)
- Analysis: calibration vs. validation split (7 calibration, 3 held-out validation storms)
- Expected finding: NSE ≈ 0.65–0.75 for moderate events; lower for extreme events (limitation of Green-Ampt parameterisation without local soil data)
- Comparison: AquaFlow twin NSE vs. lumped HBV benchmark — hypothesis: comparable or marginally better, justifying the higher-fidelity distributed approach

**6.2 Experiment 2 Results: RL Agent Capture Efficiency**
- Table: CE%, SP, FR for conditions A (static), B (rule-based), C (AquaFlow PPO), D (AquaFlow SAC), per storm scenario category (moderate / intense / extreme)
- Analysis: paired Wilcoxon signed-rank test (non-parametric; small sample n=50); effect size (Cohen's d)
- Expected finding: PPO agent CE ≈ +12–18pp vs. static gate on moderate events; smaller gain on extreme events (saturation effect); SP < 4% gate-open time above turbidity threshold

**6.3 Experiment 3 Results: Robustness Under Data Degradation**
- Figure: CE% retention curve vs. input data quality tier (full data / ERA5-only / climatological moisture)
- Analysis: thresholds for rule-based fallback trigger; AquaFlow uncertainty quantification using MC dropout on policy network
- Expected finding: CE retention ≥ 75% under ERA5-only; degrades below 60% under climatological moisture only — suggests a hard lower bound on required data quality for deployment

**6.4 Failure Analysis (answering RQ4)**
- Taxonomy: (a) extreme event saturation — catchment overwhelmed, gate position irrelevant; (b) prolonged low-intensity rain — turbidity stays below threshold throughout, rule-based sufficient; (c) data blackout — no soil moisture, no rainfall forecast — fallback to conservative open-gate until turbidity proxy exceeded
- Recommendation: integrate a simple embedded turbidity sensor at the dam inlet as minimum viable hardware upgrade

**6.5 Comparison with Prior Work**
- Position in literature: first RL application to semi-arid reservoir capture; comparison with Sadler et al. (2019) and Mullapudi et al. (2020) on methodological dimensions (not directly on metrics, as domains differ)

---

### Chapter 7 — Discussion

**7.1 Theoretical Contributions**
- First Gymnasium-compatible simulation environment for semi-arid reservoir catchment hydrology — establishes a reusable benchmark for future RL-for-water research
- Evidence that short-duration gate scheduling (15-minute timestep) combined with turbidity-proxy safety constraints can substantially increase capture efficiency without physical infrastructure change
- Quantified relationship between input data quality and RL policy performance — provides data-requirement guidance for practical deployment
- Demonstrates that official EU WFD/RBMP spatial infrastructure (WFS-accessible, legally authoritative) is sufficient to programmatically construct a hydraulic simulation topology without manual model-building — establishing a replicable pattern for any EU member state river basin
- First application of NetworkX graph topology to derive RL gate-placement candidates from flood-zone intersection geometry, converting a planning GIS layer into a CS action space definition

**7.2 Practical Implications**
- Zero hardware change needed: AquaFlow requires only that existing gates are motorised and connected to a SCADA system accepting set-point commands — an upgrade costing approximately €15,000–30,000 per gate, amortised in < 2 wet seasons at DAM-water vs. desalination cost differential
- Economic quantification grounded in official data: captured volume improvement (MCM/year) × €0.75/m³ cost differential (desalination vs. dam) = direct € savings, overlaid on `KYE_Irrigation_boundaries` to express impact as irrigated hectares sustained — a number directly legible to WDD and Ministry of Agriculture stakeholders
- Replicability: the same pipeline applies to any EU river basin where RBMP WFS layers are published — the programmatic SWMM-from-graph approach is not Cyprus-specific
- Policy pathway strengthened: results framed as a critique of current 3rd RBMP implementation using the RBMP’s own datasets — a standard of evidence directly relevant to 4th RBMP preparation (due ~2027)

**7.3 Limitations**
- Turbidity proxy is a heuristic model, not a calibrated physical measurement — sediment transport physics is not modelled to the standard of a full SWAT or HSPF model
- pyswmm (SWMM 5) uses kinematic wave channel routing, which underestimates backwater effects; hydraulic accuracy improves if HEC-RAS 2D integration is pursued in future work
- No physical sensors were installed; the digital twin cannot self-update from real-time dam telemetry in the current implementation
- RL training relies on synthetic storm augmentation; if real storm statistics shift outside the augmentation range (climate change), retraining is required

**7.4 Ethical and Safety Considerations**
- AquaFlow is a simulation and decision-support tool only; gate outputs are not connected to physical actuators in this work
- Should future operationalisation occur, physical fail-safes (mechanical flood bypass, manual override) must take strict precedence over software outputs
- Water allocation is a politically sensitive domain in Cyprus; this work addresses engineering efficiency only and takes no position on inter-sectoral allocation policy

---

### Chapter 8 — Conclusion

**8.1 Summary of Findings**
- RQ1: Primary capture losses in the Asprokremmos catchment attributable to (a) antecedent soil moisture deficit absorbing first-hour runoff, (b) turbidity-triggered bypass discarding clean water following the first flush, and (c) gate response latency relative to peak flow time-of-concentration
- RQ2: Digital twin achieves NSE ≈ 0.65–0.75 on historical storm events using publicly available DEM, ERA5, and ESA CCI data alone — sufficient fidelity for RL training without proprietary sensors
- RQ3: AquaFlow PPO agent achieves a CE improvement of approximately +12–18pp vs. static gate on moderate storm scenarios while maintaining siltation and flood safety constraints
- RQ4: RL approach remains beneficial under ERA5-only input; degrades to near-rule-based performance under climatological soil moisture — establishing the minimum-data threshold for safe deployment

**8.2 Contribution to Knowledge**
- First open digital twin of a Mediterranean semi-arid dam catchment constructed from freely available remote sensing and meteorological data
- First application of RL to storm-event capture maximisation in a reservoir catchment context, with explicit turbidity and flood safety constraints
- Quantified digital twin fidelity characterisation against 10 years of WDD historical records — the first such calibration published for a Cypriot dam catchment
- Failure taxonomy for RL-based gate control under varying data quality conditions, providing evidence-based deployment guidance
- Open-source `aquaflow-env` Gymnasium environment enabling direct replication and extension to other semi-arid basins

**8.3 Future Work**
- Physical sensor integration: embedding a low-cost optical turbidity sensor at the dam inlet would close the proxy-to-measurement gap and enable real-time twin synchronisation
- HEC-RAS 2D hydraulic core: replacing SWMM's kinematic wave router with HEC-RAS 2D shallow-water equations for higher fidelity in extreme events
- Multi-objective MAR routing: extending the RL action space to include Ezousa riverbed injection-gate control, coupling surface capture with aquifer recharge optimisation
- Climate-change robustness: retraining under CMIP6 downscaled scenarios for Cyprus (RCP 4.5 / 8.5) to assess long-term policy durability
- Deployment pilot: partnership with WDD Paphos for a monitored dry-run through the 2027–28 wet season — AquaFlow outputs reviewed in parallel with operator decisions, no physical actuation

---
