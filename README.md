# Indian Railways Traffic Analysis and Management Platform

An enterprise decision-support, simulation, and corridor analysis platform engineered for Indian Railways operations, traffic controllers, section engineers, and railway analysts.

> **Operational Disclaimer:**  
> This software is strictly a **decision-support and simulation system**. It does **not** issue actual railway movement authorities, nor does it control signalling, points, electronic interlocking, or track circuits.

---

## 1. System Architecture & Tech Stack

```
   ┌─────────────────────────────────────────────────────────────┐
   │                   React 18 + TypeScript UI                  │
   │      (Tailwind CSS + Leaflet OSM + Recharts + Lucide)       │
   └──────────────────────────────┬──────────────────────────────┘
                                  │ JSON REST APIs
   ┌──────────────────────────────▼──────────────────────────────┐
   │                    Python FastAPI Backend                   │
   │               (Uvicorn + Pydantic + ReportLab)              │
   ├──────────────────────────────┬──────────────────────────────┤
   │       Analysis Engines       │       Export Services        │
   │  • CrossingEngine            │  • CSV Engine                │
   │  • OvertakingEngine          │  • ReportLab PDF Engine      │
   │  • IntermediateAnalyzer      │  • GeoJSON Streamer          │
   │  • Kinematic Trajectory      │  • Congestion Modeler        │
   └──────────────────────────────┬──────────────────────────────┘
                                  │ SQLAlchemy 2.0 ORM
   ┌──────────────────────────────▼──────────────────────────────┐
   │                  PostgreSQL Database Engine                 │
   │  (16 Relational Tables: Zones, Divisions, Stations, Trains, │
   │   Stops, Corridors, Movements, Crossings, Overtakes, Yard)  │
   └─────────────────────────────────────────────────────────────┘
```

- **Frontend**: React.js 18, TypeScript, Tailwind CSS, Lucide React icons
- **Map Visualizations**: Leaflet, React-Leaflet, OpenStreetMap verified rail geometry
- **Charts & Marey Stringline**: Recharts, SVG Kinematic Canvas
- **Backend**: Python 3.11+, FastAPI, Uvicorn
- **Data Analysis**: Pandas, NumPy, Scipy
- **Database**: PostgreSQL (with automated SQLite fallback for instant zero-dependency local runs)
- **Reporting**: ReportLab (official PDF generation), Python CSV Engine
- **Testing**: Pytest & Starlette TestClient (100% test pass rate)
- **Containerization**: Docker, Docker Compose, Nginx

---

## 2. Key Modules & Functional Capabilities

### 1. Main Dashboard
- High-level KPIs: Total registered trains, stations, corridors, daily train movements, crossings detected, overtakes detected, overtaken trains, and station yard events.
- Data verification classification breakdown: **Verified Actual** (COA/FOIS movement logs), **Predicted** (WTT Master Timetable match), and **Simulated** (kinematic section trajectory).
- Zone (WR / CR), Division (MMCT, BRC, ADI, BB, BSL, PA), and Corridor sector filtering.
- Visual train category distribution pie chart and golden corridor operational matrix.

### 2. Railway Corridor Infrastructure Management
- Pre-loaded with official Indian Railways golden corridors:
  1. **Mumbai Central – Ahmedabad (MMCT – ADI)** (491.0 km, Double Line 25kV AC, MPS 130 km/h)
  2. **Mumbai Central – Surat (MMCT – ST)** (263.0 km, High-density trunk route)
  3. **Mumbai CSMT – Pune (CSMT – PUNE)** (192.0 km, Bhor Ghat incline 1 in 37)
  4. **Nashik Road – Mumbai CSMT (NK – CSMT)** (188.0 km, Thal Ghat incline)
  5. **Bhusawal – Nashik Road (BSL – NK)** (257.0 km, Khandesh mainline)
- Geographical route sequencing, intermediate stations milestone chainage, platform configurations, track layouts, and speed limits.
- Full corridor editing, CSV export (`/api/v1/corridors/{id}/export-csv`) and CSV import.

### 3. Train Master Database
- Comprehensive train records with strict duplicate prevention:
  - Train Number, Name, Category (Vande Bharat, Rajdhani, Shatabdi, Superfast, Mail/Express, Passenger, Freight), Origin, Destination, Operating Days mask (`1111111`), Scheduled Running Speed, Maximum Permissible Speed (MPS), and Priority Rank.
  - Complete working timetable stop sequences: Station code, Arrival, Departure, Halt Duration, Platform Number, and Passing profile.
  - Sample trains seeded: `20901/20902` Vande Bharat, `12009/12010` Shatabdi, `12951/12952` Mumbai Rajdhani, `19015` Saurashtra Express, `BOXN-40291` Freight, `12123/12124` Deccan Queen, `22221/22222` Nizamuddin Rajdhani, etc.

### 4. Train Crossing Analysis Engine
- Dedicated mathematical crossing engine analyzing opposite-direction trains (UP vs DOWN).
- **Simultaneous Station Dwell**: Detects when two trains occupy station loops/platforms concurrently:
  $$\max(t_{1,\text{arr}}, t_{2,\text{arr}}) \le \min(t_{1,\text{dep}}, t_{2,\text{dep}})$$
- **Block Section Crossing**: Kinematic trajectory intersection solving for exact milestone $x^*$ and minute $t^*$:
  $$t^* = \frac{x_B - x_A + v_1 t_{1,\text{dep}} + v_2 t_{2,\text{dep}}}{v_1 + v_2}$$
- Displays train numbers, categories, scheduled arrival/departure times, crossing section, confidence score, and verification status.
- One-click "Run Crossing Engine" recomputation, CSV and official PDF report generation.

### 5. Overtaking Analysis Module
- Dedicated module analyzing same-direction movements (both DOWN or both UP).
- **Loop Line Precedence**: Faster train overtaking slower train while slower train is halted on a loop line ($\ge 8$ min detention).
- **Section Sequence Inversion**: Higher-speed train overtaking slower train on multi-track or automatic block signalling sections.
- Weekday-specific filtering, time difference calculation, loop detention duration tracking.
- CSV and official PDF report download.

### 6. Station Yard Traffic Module
- Granular tracking of station lines:
  - Platform traffic, Loop line traffic, Yard traffic, Siding traffic, Through traffic, Arrival traffic, Departure traffic, Shunting records.
- Track numbers, entry/exit time windows, occupancy duration, locomotive detachment, and rake examination logs.

### 7. Intermediate Station Section Analyzer
- Select any two stations on a corridor to dynamically extract:
  - Intermediate stations in sequence
  - Inter-station distance ($\Delta d$) and cumulative mileage
  - Stopping trains vs non-stop through passing trains
  - Crossings and overtakes occurring in that sub-section
  - Expand/collapse station details

### 8. Interactive Traffic Timeline (Marey Stringline Diagram)
- Standard railway graphical time-distance stringline diagram:
  - X-axis: Time of day from 00:00 to 24:00 (hourly increments)
  - Y-axis: Stations plotted proportional to their distance along the corridor
  - Slanted trajectory lines for each train, color-coded by category (Vande Bharat = Indigo, Rajdhani = Red, Shatabdi = Sky Blue, Express = Amber, Freight = Brown)
  - Flat horizontal segments representing station dwells
  - Crossing points rendered as circular cyan intersection nodes
  - Overtaking points rendered as purple triangle nodes
  - Full filter suite: Train number, Category, Weekday, Event type, Corridor

### 9. Interactive Railway Network Map (Leaflet)
- Interactive map rendered with Leaflet and OpenStreetMap tiles.
- Corridor tracks plotted with real coordinates and line-type styling.
- Station pins showing code, name, platform count, and junction classification.
- **Dynamic 24-Hour Time Scrubber**: Scrub across 00:00 to 24:00 to simulate train positions in real time!
- Moving train icons with directional heading arrows, instantaneous velocity, status, and next halt.

### 10. Advanced Analytics & Diagnostic Reports
- 24-hour corridor hourly saturation and congestion curve.
- Headway bottleneck detection for block sections under heavy crossing/overtaking stress.
- Speed vs MPS comparison across train categories.
- Station traffic call ranking.
- Weekday capacity distribution.
- PDF and CSV reporting.

### 11. Data Sources, Audit Logs & Bulk Ingestion
- Ingestion of CSV files for Stations, Corridors, Trains, and Yard Events.
- Attributed data source reliability tracking (FOIS, COA, NTES, Field Sensors).
- Immutable audit log records for operational traceability.

---

## 3. Database Schema (16 Tables)

The database matches the specification:
1. `railway_zones`: ID, Code (WR, CR), Name, Headquarters.
2. `railway_divisions`: ID, Zone ID, Code (MMCT, BRC, ADI, BB, BSL, PA), Name, Headquarters.
3. `stations`: ID, Code, Name, Zone ID, Division ID, State, Lat, Lng, Platforms, Tracks, Loop Lines, Category, Electrification, Is Junction, Verified.
4. `corridors`: ID, Code, Name, Zone ID, Origin Station ID, Destination Station ID, Total Distance (KM), Line Type, Max Speed, Description.
5. `corridor_stations`: ID, Corridor ID, Station ID, Sequence Number, Distance From Origin (KM), Inter Station Distance (KM), Speed Limit, Tracks Count.
6. `data_sources`: ID, Name (FOIS, COA, NTES, Sensors), Source Type, Description, Reliability Score, Is Authorized.
7. `trains`: ID, Train Number, Name, Category, Origin ID, Destination ID, Operating Days (`1111111`), Scheduled Speed, Max Speed, Rake Type, Priority.
8. `train_routes`: ID, Train ID, Corridor ID, Direction (DOWN/UP), Variant Name, Is Primary.
9. `train_stops`: ID, Train ID, Station ID, Sequence, Arrival Time, Departure Time, Halt Duration (Mins), Distance, Platform Number, Is Through Pass.
10. `train_movements`: ID, Train ID, Corridor ID, Section From ID, Section To ID, Sched Entry/Exit, Actual Entry/Exit, Status, Confidence Score.
11. `crossing_events`: ID, Corridor ID, Train 1 ID, Train 2 ID, Station ID, Section From/To IDs, Sched Time, Actual Time, Directions, Status, Confidence.
12. `overtaking_events`: ID, Corridor ID, Overtaking Train ID, Overtaken Train ID, Station ID, Section From/To IDs, Sched Time, Status, Confidence.
13. `station_yard_events`: ID, Station ID, Train ID, Event Category (Platform, Loop, Yard, Siding, Shunting), Track Number, Entry/Exit, Status.
14. `traffic_records`: ID, Corridor ID, Station ID, Record Date, Hour Of Day (0-23), Total Trains, Passenger, Freight, Avg Speed, Congestion Index.
15. `users`: ID, Username, Email, Hashed Password, Role, Is Active.
16. `audit_logs`: ID, User ID, Action, Entity Type, Entity ID, Details, IP Address, Timestamp.

---

## 4. Running the Platform

### Option A: Quick Local Run (Zero Configuration)

The platform is designed to run locally using Python and Node.js without needing external setup.

#### 1. Backend Setup:
```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```
- API Documentation (Swagger): [http://localhost:8000/docs](http://localhost:8000/docs)
- Interactive Health Check: [http://localhost:8000/health](http://localhost:8000/health)
*(The database will automatically initialize and seed all Indian Railways master data on startup)*

#### 2. Frontend Setup:
```bash
cd frontend
npm install
npm run dev
```
- Access the Application in your browser: [http://localhost:5173](http://localhost:5173)

---

### Option B: Docker Compose (PostgreSQL Production Setup)

```bash
docker-compose up --build
```
- **Frontend Web UI**: [http://localhost:5173](http://localhost:5173)
- **FastAPI Backend**: [http://localhost:8000](http://localhost:8000)
- **Interactive API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **PostgreSQL Database**: Port `5432` (`postgres` / `postgrespassword`, DB: `ir_traffic`)

---

### Option C: Zero-Friction Vercel Deployment

The repository is configured for immediate deployment to Vercel:

1. **Connect Repository**: Import `indian-railways-traffic-analysis-and-management-system-software` in your Vercel Dashboard.
2. **Build Settings**:
   - **Framework Preset**: `Vite` (auto-detected)
   - **Root Directory**: `./` (or `frontend`)
   - **Build Command**: `npm run build`
   - **Output Directory**: `frontend/dist` (or `dist` if root is `frontend`)
3. **Environment Variables** *(optional)*:
   - `VITE_API_URL`: URL of your deployed FastAPI backend (e.g. on Railway, Render, or Fly.io).
   - If `VITE_API_URL` is omitted, the frontend automatically falls back to the embedded **Decision-Support Mock Engine & Seed Data**, giving you 100% interactive access to all features (Crossing Engine, Overtaking, Yard, Marey Diagram, Leaflet Map with time scrubber, Analytics) with zero API failures.
4. **Click Deploy**: Vercel will build and deploy without errors. Both root-level and `frontend/` SPAs include route rewrites (`vercel.json`).

---

## 5. Verification & Testing

The platform includes comprehensive test suites covering crossing detection, overtaking identification, intermediate section extraction, duplicate train prevention, and REST endpoints.

Run the test suite:
```bash
cd backend
python -m pytest -v
```

**Test Coverage Results:**
```
tests/test_api_endpoints.py::test_dashboard_stats PASSED
tests/test_api_endpoints.py::test_corridors_api PASSED
tests/test_api_endpoints.py::test_stations_api PASSED
tests/test_api_endpoints.py::test_trains_api_and_duplicate_prevention PASSED
tests/test_api_endpoints.py::test_crossing_events_api PASSED
tests/test_api_endpoints.py::test_overtaking_events_api PASSED
tests/test_api_endpoints.py::test_yard_events_api PASSED
tests/test_api_endpoints.py::test_timeline_api PASSED
tests/test_api_endpoints.py::test_map_network_and_positions PASSED
tests/test_api_endpoints.py::test_analysis_endpoints PASSED
tests/test_crossing_engine.py::test_time_conversions PASSED
tests/test_crossing_engine.py::test_crossing_detection PASSED
tests/test_intermediate_analysis.py::test_intermediate_analysis PASSED
tests/test_overtaking_engine.py::test_overtaking_detection PASSED

======================= 14 passed in 5.24s =======================
```
All 14 tests pass 100%.

---

## 6. API Endpoint Summary

| Route | Method | Description |
| :--- | :--- | :--- |
| `/api/v1/dashboard/stats` | `GET` | Dashboard KPI metrics, verification breakdown & corridor matrix |
| `/api/v1/corridors` | `GET/POST` | List and create railway corridors |
| `/api/v1/corridors/{id}` | `GET/PUT` | Corridor stations sequence, distances & platform details |
| `/api/v1/corridors/{id}/export-csv` | `GET` | Download corridor station chainage as CSV |
| `/api/v1/stations` | `GET/POST` | Stations search, coordinates, platforms & categories |
| `/api/v1/trains` | `GET/POST` | Train master database (with duplicate check prevention) |
| `/api/v1/crossing-events` | `GET` | Crossing events with direction, timings, section & status |
| `/api/v1/crossing-events/run-engine` | `POST` | Trigger crossing analysis engine calculation |
| `/api/v1/overtaking-events` | `GET` | Overtaking events with detention, category & precedence |
| `/api/v1/overtaking-events/run-engine`| `POST` | Trigger overtaking analysis engine calculation |
| `/api/v1/yard-events` | `GET/POST` | Station platform, loop line, yard, siding & shunting records |
| `/api/v1/intermediate-analysis` | `GET` | Intermediate stations between any two stations on corridor |
| `/api/v1/timeline/corridor/{id}` | `GET` | Trajectories and events for Time-Distance Marey Diagram |
| `/api/v1/map/network` | `GET` | GeoJSON route polylines and station coordinates |
| `/api/v1/map/train-positions` | `GET` | Active train positions interpolated at minute of day (0-1439) |
| `/api/v1/analysis/corridor-congestion` | `GET` | 24-hr saturation curve and bottleneck diagnostic |
| `/api/v1/analysis/category-comparison` | `GET` | Speed and halt performance by train category |
| `/api/v1/reports/crossings/pdf` | `GET` | Download official crossing analysis PDF report |
| `/api/v1/reports/crossings/csv` | `GET` | Download crossing events CSV report |
| `/api/v1/reports/overtakings/pdf` | `GET` | Download official overtaking analysis PDF report |
| `/api/v1/imports/csv` | `POST` | Bulk CSV dataset ingestion for stations, trains, yard |
