import logging
from sqlalchemy.orm import Session
from app.models.database_models import (
    RailwayZone, RailwayDivision, Station, Corridor, CorridorStation,
    Train, TrainStop, TrainMovement, CrossingEvent, OvertakingEvent,
    StationYardEvent, TrafficRecord, DataSource, User
)

logger = logging.getLogger(__name__)

def seed_database(db: Session):
    # Check if already seeded
    if db.query(RailwayZone).first():
        logger.info("Database already seeded.")
        return

    logger.info("Starting Indian Railways Master Data Seeding...")

    # 1. Data Sources
    sources = [
        DataSource(name="FOIS (Freight Operations Information System)", source_type="API Feed", description="Centre for Railway Information Systems (CRIS) Freight tracking", reliability_score=0.99, is_authorized=True),
        DataSource(name="COA (Control Office Application)", source_type="API Feed", description="Division Control Office Real-time Section Timetable & Graph", reliability_score=0.99, is_authorized=True),
        DataSource(name="NTES (National Train Enquiry System)", source_type="API Feed", description="Passenger train spotters & GPS stream", reliability_score=0.97, is_authorized=True),
        DataSource(name="IRCTC Working Timetable Master 2026", source_type="Timetable Master", description="Official Western & Central Railway WTT Schedule", reliability_score=0.98, is_authorized=True),
        DataSource(name="Axle Counter & Track Circuit Sensors", source_type="Field Sensor", description="Electronic Interlocking & Section Block Proving", reliability_score=0.995, is_authorized=True)
    ]
    db.add_all(sources)
    db.flush()

    # 2. Users
    user = User(
        username="controller_wr",
        email="chief.controller@wr.railnet.gov.in",
        hashed_password="scrypt:32768:8:1$hashedpasswordplaceholder",
        role="Chief Controller",
        is_active=True
    )
    db.add(user)
    db.flush()

    # 3. Railway Zones
    zones = [
        RailwayZone(code="WR", name="Western Railway", headquarters="Churchgate, Mumbai"),
        RailwayZone(code="CR", name="Central Railway", headquarters="Chhatrapati Shivaji Maharaj Terminus, Mumbai")
    ]
    db.add_all(zones)
    db.flush()

    wr = db.query(RailwayZone).filter(RailwayZone.code == "WR").first()
    cr = db.query(RailwayZone).filter(RailwayZone.code == "CR").first()

    # 4. Railway Divisions
    divisions = [
        RailwayDivision(zone_id=wr.id, code="MMCT", name="Mumbai WR Division", headquarters="Mumbai Central"),
        RailwayDivision(zone_id=wr.id, code="BRC", name="Vadodara Division", headquarters="Vadodara"),
        RailwayDivision(zone_id=wr.id, code="ADI", name="Ahmedabad Division", headquarters="Ahmedabad"),
        RailwayDivision(zone_id=cr.id, code="BB", name="Mumbai CR Division", headquarters="CSMT Mumbai"),
        RailwayDivision(zone_id=cr.id, code="BSL", name="Bhusawal Division", headquarters="Bhusawal"),
        RailwayDivision(zone_id=cr.id, code="PA", name="Pune Division", headquarters="Pune")
    ]
    db.add_all(divisions)
    db.flush()

    div_mmct = db.query(RailwayDivision).filter(RailwayDivision.code == "MMCT").first()
    div_brc = db.query(RailwayDivision).filter(RailwayDivision.code == "BRC").first()
    div_adi = db.query(RailwayDivision).filter(RailwayDivision.code == "ADI").first()
    div_bb = db.query(RailwayDivision).filter(RailwayDivision.code == "BB").first()
    div_bsl = db.query(RailwayDivision).filter(RailwayDivision.code == "BSL").first()
    div_pa = db.query(RailwayDivision).filter(RailwayDivision.code == "PA").first()

    # 5. Stations (Real coordinates, platforms, loop lines)
    stations_data = [
        # WR Corridor (Mumbai Central - Ahmedabad)
        {"code": "MMCT", "name": "Mumbai Central", "zone_id": wr.id, "division_id": div_mmct.id, "state": "Maharashtra", "lat": 18.9696, "lng": 72.8193, "pf": 7, "tracks": 10, "loops": 3, "cat": "NSG-1", "junc": True},
        {"code": "BVI", "name": "Borivali", "zone_id": wr.id, "division_id": div_mmct.id, "state": "Maharashtra", "lat": 19.2290, "lng": 72.8574, "pf": 8, "tracks": 10, "loops": 2, "cat": "NSG-2", "junc": True},
        {"code": "PLG", "name": "Palghar", "zone_id": wr.id, "division_id": div_mmct.id, "state": "Maharashtra", "lat": 19.6967, "lng": 72.7655, "pf": 3, "tracks": 4, "loops": 2, "cat": "NSG-3", "junc": False},
        {"code": "DRD", "name": "Dahanu Road", "zone_id": wr.id, "division_id": div_mmct.id, "state": "Maharashtra", "lat": 19.9740, "lng": 72.7410, "pf": 4, "tracks": 6, "loops": 2, "cat": "NSG-3", "junc": False},
        {"code": "VAPI", "name": "Vapi", "zone_id": wr.id, "division_id": div_mmct.id, "state": "Gujarat", "lat": 20.3713, "lng": 72.9044, "pf": 4, "tracks": 5, "loops": 2, "cat": "NSG-2", "junc": False},
        {"code": "BL", "name": "Valsad", "zone_id": wr.id, "division_id": div_mmct.id, "state": "Gujarat", "lat": 20.6100, "lng": 72.9261, "pf": 5, "tracks": 7, "loops": 3, "cat": "NSG-2", "junc": True},
        {"code": "NVS", "name": "Navsari", "zone_id": wr.id, "division_id": div_mmct.id, "state": "Gujarat", "lat": 20.9467, "lng": 72.9278, "pf": 3, "tracks": 4, "loops": 1, "cat": "NSG-3", "junc": False},
        {"code": "ST", "name": "Surat", "zone_id": wr.id, "division_id": div_mmct.id, "state": "Gujarat", "lat": 21.2049, "lng": 72.8407, "pf": 6, "tracks": 8, "loops": 3, "cat": "NSG-1", "junc": True},
        {"code": "AKV", "name": "Ankleshwar Jn", "zone_id": wr.id, "division_id": div_brc.id, "state": "Gujarat", "lat": 21.6268, "lng": 73.0031, "pf": 4, "tracks": 5, "loops": 2, "cat": "NSG-3", "junc": True},
        {"code": "BH", "name": "Bharuch Jn", "zone_id": wr.id, "division_id": div_brc.id, "state": "Gujarat", "lat": 21.7051, "lng": 72.9959, "pf": 5, "tracks": 6, "loops": 2, "cat": "NSG-2", "junc": True},
        {"code": "BRC", "name": "Vadodara Jn", "zone_id": wr.id, "division_id": div_brc.id, "state": "Gujarat", "lat": 22.3107, "lng": 73.1812, "pf": 7, "tracks": 12, "loops": 4, "cat": "NSG-1", "junc": True},
        {"code": "ANND", "name": "Anand Jn", "zone_id": wr.id, "division_id": div_brc.id, "state": "Gujarat", "lat": 22.5645, "lng": 72.9289, "pf": 6, "tracks": 8, "loops": 3, "cat": "NSG-2", "junc": True},
        {"code": "ND", "name": "Nadiad Jn", "zone_id": wr.id, "division_id": div_brc.id, "state": "Gujarat", "lat": 22.6916, "lng": 72.8634, "pf": 4, "tracks": 5, "loops": 2, "cat": "NSG-3", "junc": True},
        {"code": "MAN", "name": "Maninagar", "zone_id": wr.id, "division_id": div_adi.id, "state": "Gujarat", "lat": 22.9978, "lng": 72.6033, "pf": 2, "tracks": 3, "loops": 1, "cat": "NSG-4", "junc": False},
        {"code": "ADI", "name": "Ahmedabad Jn", "zone_id": wr.id, "division_id": div_adi.id, "state": "Gujarat", "lat": 23.0225, "lng": 72.5714, "pf": 12, "tracks": 16, "loops": 5, "cat": "NSG-1", "junc": True},

        # CR Corridor (Mumbai CSMT - Pune)
        {"code": "CSMT", "name": "Mumbai CSMT", "zone_id": cr.id, "division_id": div_bb.id, "state": "Maharashtra", "lat": 18.9400, "lng": 72.8353, "pf": 18, "tracks": 20, "loops": 4, "cat": "NSG-1", "junc": True},
        {"code": "DR", "name": "Dadar Central", "zone_id": cr.id, "division_id": div_bb.id, "state": "Maharashtra", "lat": 19.0178, "lng": 72.8478, "pf": 8, "tracks": 10, "loops": 2, "cat": "NSG-1", "junc": True},
        {"code": "TNA", "name": "Thane", "zone_id": cr.id, "division_id": div_bb.id, "state": "Maharashtra", "lat": 19.1860, "lng": 72.9757, "pf": 10, "tracks": 12, "loops": 2, "cat": "NSG-1", "junc": True},
        {"code": "KYN", "name": "Kalyan Jn", "zone_id": cr.id, "division_id": div_bb.id, "state": "Maharashtra", "lat": 19.2354, "lng": 73.1299, "pf": 8, "tracks": 14, "loops": 4, "cat": "NSG-1", "junc": True},
        {"code": "KJT", "name": "Karjat Jn", "zone_id": cr.id, "division_id": div_bb.id, "state": "Maharashtra", "lat": 18.9100, "lng": 73.3200, "pf": 4, "tracks": 6, "loops": 3, "cat": "NSG-3", "junc": True},
        {"code": "KAD", "name": "Khandala", "zone_id": cr.id, "division_id": div_pa.id, "state": "Maharashtra", "lat": 18.7610, "lng": 73.3680, "pf": 3, "tracks": 4, "loops": 2, "cat": "NSG-4", "junc": False},
        {"code": "LNL", "name": "Lonavala", "zone_id": cr.id, "division_id": div_pa.id, "state": "Maharashtra", "lat": 18.7557, "lng": 73.4091, "pf": 4, "tracks": 5, "loops": 2, "cat": "NSG-2", "junc": False},
        {"code": "TGN", "name": "Talegaon", "zone_id": cr.id, "division_id": div_pa.id, "state": "Maharashtra", "lat": 18.7300, "lng": 73.6800, "pf": 3, "tracks": 4, "loops": 2, "cat": "NSG-4", "junc": False},
        {"code": "CCH", "name": "Chinchwad", "zone_id": cr.id, "division_id": div_pa.id, "state": "Maharashtra", "lat": 18.6270, "lng": 73.7930, "pf": 4, "tracks": 4, "loops": 1, "cat": "NSG-3", "junc": False},
        {"code": "SVJR", "name": "Shivajinagar", "zone_id": cr.id, "division_id": div_pa.id, "state": "Maharashtra", "lat": 18.5314, "lng": 73.8446, "pf": 2, "tracks": 3, "loops": 1, "cat": "NSG-3", "junc": False},
        {"code": "PUNE", "name": "Pune Jn", "zone_id": cr.id, "division_id": div_pa.id, "state": "Maharashtra", "lat": 18.5284, "lng": 73.8744, "pf": 6, "tracks": 10, "loops": 4, "cat": "NSG-1", "junc": True},

        # CR Corridor (Kasara / Nashik Road / Bhusawal)
        {"code": "KSRA", "name": "Kasara", "zone_id": cr.id, "division_id": div_bb.id, "state": "Maharashtra", "lat": 19.6450, "lng": 73.4850, "pf": 4, "tracks": 6, "loops": 3, "cat": "NSG-4", "junc": False},
        {"code": "IGP", "name": "Igatpuri", "zone_id": cr.id, "division_id": div_bb.id, "state": "Maharashtra", "lat": 19.6975, "lng": 73.5630, "pf": 4, "tracks": 8, "loops": 4, "cat": "NSG-3", "junc": True},
        {"code": "DVL", "name": "Devlali", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 19.9100, "lng": 73.8200, "pf": 3, "tracks": 4, "loops": 2, "cat": "NSG-3", "junc": False},
        {"code": "NK", "name": "Nashik Road", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 19.9575, "lng": 73.8340, "pf": 4, "tracks": 6, "loops": 3, "cat": "NSG-2", "junc": False},
        {"code": "NR", "name": "Niphad", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 20.0900, "lng": 74.1100, "pf": 2, "tracks": 3, "loops": 1, "cat": "NSG-5", "junc": False},
        {"code": "LS", "name": "Lasalgaon", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 20.1470, "lng": 74.2280, "pf": 3, "tracks": 4, "loops": 2, "cat": "NSG-4", "junc": False},
        {"code": "MMR", "name": "Manmad Jn", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 20.2544, "lng": 74.4420, "pf": 6, "tracks": 10, "loops": 4, "cat": "NSG-2", "junc": True},
        {"code": "NGN", "name": "Nandgaon", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 20.3120, "lng": 74.6550, "pf": 3, "tracks": 4, "loops": 1, "cat": "NSG-4", "junc": False},
        {"code": "CSN", "name": "Chalisgaon Jn", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 20.4630, "lng": 75.0150, "pf": 4, "tracks": 6, "loops": 2, "cat": "NSG-3", "junc": True},
        {"code": "PC", "name": "Pachora Jn", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 20.6690, "lng": 75.3520, "pf": 3, "tracks": 5, "loops": 2, "cat": "NSG-4", "junc": True},
        {"code": "JL", "name": "Jalgaon Jn", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 21.0077, "lng": 75.5626, "pf": 5, "tracks": 8, "loops": 3, "cat": "NSG-2", "junc": True},
        {"code": "BSL", "name": "Bhusawal Jn", "zone_id": cr.id, "division_id": div_bsl.id, "state": "Maharashtra", "lat": 21.0455, "lng": 75.7885, "pf": 8, "tracks": 16, "loops": 6, "cat": "NSG-1", "junc": True}
    ]

    stn_objs = {}
    for s_info in stations_data:
        stn = Station(
            code=s_info["code"],
            name=s_info["name"],
            zone_id=s_info["zone_id"],
            division_id=s_info["division_id"],
            state=s_info["state"],
            latitude=s_info["lat"],
            longitude=s_info["lng"],
            number_of_platforms=s_info["pf"],
            number_of_tracks=s_info["tracks"],
            loop_lines=s_info["loops"],
            category=s_info["cat"],
            is_junction=s_info["junc"],
            verified=True
        )
        db.add(stn)
        stn_objs[s_info["code"]] = stn
    db.flush()

    # 6. Corridors
    corridors_def = [
        {
            "code": "MMCT-ADI",
            "name": "Mumbai Central – Ahmedabad",
            "zone_id": wr.id,
            "origin": "MMCT",
            "dest": "ADI",
            "dist": 491.0,
            "line_type": "Double Broad Gauge 25kV AC (Automatic Block)",
            "speed": 130,
            "desc": "Western Railway Golden Corridor high-density trunk line connecting Mumbai financial capital to Gujarat industrial hub.",
            "stations": [
                ("MMCT", 0.0), ("BVI", 30.0), ("PLG", 87.0), ("DRD", 124.0), ("VAPI", 168.0),
                ("BL", 194.0), ("NVS", 233.0), ("ST", 263.0), ("AKV", 313.0), ("BH", 322.0),
                ("BRC", 392.0), ("ANND", 427.0), ("ND", 446.0), ("MAN", 488.0), ("ADI", 491.0)
            ]
        },
        {
            "code": "MMCT-ST",
            "name": "Mumbai Central – Surat",
            "zone_id": wr.id,
            "origin": "MMCT",
            "dest": "ST",
            "dist": 263.0,
            "line_type": "Quadruple / Double Broad Gauge (High-Density suburban & mainline)",
            "speed": 130,
            "desc": "High frequency passenger, container freight and intercity shuttle section of Western Railway.",
            "stations": [
                ("MMCT", 0.0), ("BVI", 30.0), ("PLG", 87.0), ("DRD", 124.0), ("VAPI", 168.0),
                ("BL", 194.0), ("NVS", 233.0), ("ST", 263.0)
            ]
        },
        {
            "code": "CSMT-PUNE",
            "name": "Mumbai CSMT – Pune",
            "zone_id": cr.id,
            "origin": "CSMT",
            "dest": "PUNE",
            "dist": 192.0,
            "line_type": "Double / Triple Broad Gauge (Bhor Ghat 1 in 37 incline)",
            "speed": 110,
            "desc": "Central Railway mainline crossing the Sahyadri Ghats with dedicated banker locomotives between Karjat and Lonavala.",
            "stations": [
                ("CSMT", 0.0), ("DR", 9.0), ("TNA", 33.0), ("KYN", 53.0), ("KJT", 100.0),
                ("KAD", 123.0), ("LNL", 128.0), ("TGN", 157.0), ("CCH", 175.0), ("SVJR", 189.0), ("PUNE", 192.0)
            ]
        },
        {
            "code": "NK-CSMT",
            "name": "Nashik Road – Mumbai CSMT",
            "zone_id": cr.id,
            "origin": "NK",
            "dest": "CSMT",
            "dist": 188.0,
            "line_type": "Double Broad Gauge (Thal Ghat 1 in 37 incline)",
            "speed": 110,
            "desc": "Central Railway North-East trunk route passing through Kasara Ghats with banker locomotive operations.",
            "stations": [
                ("NK", 0.0), ("DVL", 9.0), ("IGP", 51.0), ("KSRA", 67.0), ("KYN", 135.0),
                ("TNA", 155.0), ("DR", 179.0), ("CSMT", 188.0)
            ]
        },
        {
            "code": "BSL-NK",
            "name": "Bhusawal – Nashik Road",
            "zone_id": cr.id,
            "origin": "BSL",
            "dest": "NK",
            "dist": 257.0,
            "line_type": "Double Broad Gauge (Automatic Signalling & Block)",
            "speed": 130,
            "desc": "Central Railway Khandesh agricultural & passenger artery connecting Bhusawal yard to Nashik industrial corridor.",
            "stations": [
                ("BSL", 0.0), ("JL", 24.0), ("PC", 72.0), ("CSN", 117.0), ("NGN", 159.0),
                ("MMR", 184.0), ("LS", 209.0), ("NR", 226.0), ("NK", 257.0)
            ]
        }
    ]

    corridor_objs = {}
    for c_def in corridors_def:
        orig = stn_objs[c_def["origin"]]
        dest = stn_objs[c_def["dest"]]
        corr = Corridor(
            code=c_def["code"],
            name=c_def["name"],
            zone_id=c_def["zone_id"],
            origin_station_id=orig.id,
            destination_station_id=dest.id,
            total_distance_km=c_def["dist"],
            line_type=c_def["line_type"],
            max_permissible_speed=c_def["speed"],
            description=c_def["desc"]
        )
        db.add(corr)
        db.flush()
        corridor_objs[c_def["code"]] = corr

        prev_km = 0.0
        for seq, (s_code, km) in enumerate(c_def["stations"], start=1):
            s_obj = stn_objs[s_code]
            inter_km = round(km - prev_km, 2)
            prev_km = km
            cs = CorridorStation(
                corridor_id=corr.id,
                station_id=s_obj.id,
                sequence_number=seq,
                distance_from_origin_km=km,
                inter_station_distance_km=inter_km,
                speed_limit_kmh=c_def["speed"],
                tracks_count=s_obj.number_of_tracks
            )
            db.add(cs)
        db.flush()

    # 7. Trains Master Database (Real Indian Railways trains with realistic timetables)
    trains_data = [
        # 1. 20901 Vande Bharat Express (Mumbai Central -> Gandhinagar/Ahmedabad)
        {
            "number": "20901",
            "name": "Mumbai Central – Gandhinagar Capital Vande Bharat Express",
            "category": "Vande Bharat",
            "orig": "MMCT",
            "dest": "ADI",
            "days": "1111101",
            "speed": 115.0,
            "max_speed": 130,
            "rake": "Trainset-18 Semi High Speed",
            "return": "20902",
            "priority": 1,
            "corridor": "MMCT-ADI",
            "stops": [
                {"code": "MMCT", "arr": None, "dep": "06:10", "halt": 0, "pf": "5"},
                {"code": "BVI", "arr": "06:32", "dep": "06:35", "halt": 3, "pf": "6"},
                {"code": "VAPI", "arr": "07:56", "dep": "07:58", "halt": 2, "pf": "1"},
                {"code": "ST", "arr": "08:53", "dep": "08:58", "halt": 5, "pf": "1"},
                {"code": "BRC", "arr": "10:13", "dep": "10:18", "halt": 5, "pf": "2"},
                {"code": "ANND", "arr": "10:49", "dep": "10:51", "halt": 2, "pf": "3"},
                {"code": "ADI", "arr": "11:35", "dep": None, "halt": 0, "pf": "1"}
            ]
        },
        # 2. 20902 Vande Bharat Express (Ahmedabad -> Mumbai Central) [UP DIRECTION]
        {
            "number": "20902",
            "name": "Gandhinagar Capital – Mumbai Central Vande Bharat Express",
            "category": "Vande Bharat",
            "orig": "ADI",
            "dest": "MMCT",
            "days": "1111101",
            "speed": 115.0,
            "max_speed": 130,
            "rake": "Trainset-18 Semi High Speed",
            "return": "20901",
            "priority": 1,
            "corridor": "MMCT-ADI",
            "stops": [
                {"code": "ADI", "arr": None, "dep": "15:00", "halt": 0, "pf": "1"},
                {"code": "ANND", "arr": "15:40", "dep": "15:42", "halt": 2, "pf": "4"},
                {"code": "BRC", "arr": "16:13", "dep": "16:18", "halt": 5, "pf": "3"},
                {"code": "ST", "arr": "17:33", "dep": "17:38", "halt": 5, "pf": "4"},
                {"code": "VAPI", "arr": "18:38", "dep": "18:40", "halt": 2, "pf": "2"},
                {"code": "BVI", "arr": "19:32", "dep": "19:35", "halt": 3, "pf": "7"},
                {"code": "MMCT", "arr": "20:25", "dep": None, "halt": 0, "pf": "5"}
            ]
        },
        # 3. 12009 Shatabdi Express (Mumbai Central -> Ahmedabad) [DOWN]
        {
            "number": "12009",
            "name": "Mumbai Central – Ahmedabad Shatabdi Express",
            "category": "Shatabdi",
            "orig": "MMCT",
            "dest": "ADI",
            "days": "1111110",
            "speed": 98.0,
            "max_speed": 130,
            "rake": "LHB",
            "return": "12010",
            "priority": 2,
            "corridor": "MMCT-ADI",
            "stops": [
                {"code": "MMCT", "arr": None, "dep": "06:20", "halt": 0, "pf": "1"},
                {"code": "BVI", "arr": "06:43", "dep": "06:45", "halt": 2, "pf": "6"},
                {"code": "VAPI", "arr": "08:14", "dep": "08:16", "halt": 2, "pf": "1"},
                {"code": "ST", "arr": "09:15", "dep": "09:20", "halt": 5, "pf": "1"},
                {"code": "BH", "arr": "09:56", "dep": "09:58", "halt": 2, "pf": "3"},
                {"code": "BRC", "arr": "10:48", "dep": "10:53", "halt": 5, "pf": "2"},
                {"code": "ANND", "arr": "11:24", "dep": "11:26", "halt": 2, "pf": "3"},
                {"code": "ND", "arr": "11:40", "dep": "11:42", "halt": 2, "pf": "2"},
                {"code": "ADI", "arr": "12:45", "dep": None, "halt": 0, "pf": "1"}
            ]
        },
        # 4. 12010 Shatabdi Express (Ahmedabad -> Mumbai Central) [UP]
        {
            "number": "12010",
            "name": "Ahmedabad – Mumbai Central Shatabdi Express",
            "category": "Shatabdi",
            "orig": "ADI",
            "dest": "MMCT",
            "days": "1111110",
            "speed": 98.0,
            "max_speed": 130,
            "rake": "LHB",
            "return": "12009",
            "priority": 2,
            "corridor": "MMCT-ADI",
            "stops": [
                {"code": "ADI", "arr": None, "dep": "15:10", "halt": 0, "pf": "1"},
                {"code": "ND", "arr": "15:44", "dep": "15:46", "halt": 2, "pf": "1"},
                {"code": "ANND", "arr": "16:00", "dep": "16:02", "halt": 2, "pf": "4"},
                {"code": "BRC", "arr": "16:38", "dep": "16:43", "halt": 5, "pf": "3"},
                {"code": "BH", "arr": "17:32", "dep": "17:34", "halt": 2, "pf": "4"},
                {"code": "ST", "arr": "18:23", "dep": "18:28", "halt": 5, "pf": "4"},
                {"code": "VAPI", "arr": "19:28", "dep": "19:30", "halt": 2, "pf": "2"},
                {"code": "BVI", "arr": "20:46", "dep": "20:48", "halt": 2, "pf": "7"},
                {"code": "MMCT", "arr": "21:45", "dep": None, "halt": 0, "pf": "1"}
            ]
        },
        # 5. 12951 Mumbai Rajdhani Express (Mumbai Central -> New Delhi via ADI/BRC) [DOWN]
        {
            "number": "12951",
            "name": "Mumbai Central – New Delhi Tejas Rajdhani Express",
            "category": "Rajdhani",
            "orig": "MMCT",
            "dest": "ADI",
            "days": "1111111",
            "speed": 120.0,
            "max_speed": 130,
            "rake": "Tejas Sleeper LHB",
            "return": "12952",
            "priority": 1,
            "corridor": "MMCT-ADI",
            "stops": [
                {"code": "MMCT", "arr": None, "dep": "17:00", "halt": 0, "pf": "2"},
                {"code": "BVI", "arr": "17:22", "dep": "17:24", "halt": 2, "pf": "6"},
                {"code": "ST", "arr": "19:43", "dep": "19:48", "halt": 5, "pf": "1"},
                {"code": "BRC", "arr": "21:06", "dep": "21:16", "halt": 10, "pf": "2"},
                {"code": "ADI", "arr": "22:50", "dep": None, "halt": 0, "pf": "3"}
            ]
        },
        # 6. 12952 New Delhi – Mumbai Rajdhani Express [UP]
        {
            "number": "12952",
            "name": "New Delhi – Mumbai Central Tejas Rajdhani Express",
            "category": "Rajdhani",
            "orig": "ADI",
            "dest": "MMCT",
            "days": "1111111",
            "speed": 120.0,
            "max_speed": 130,
            "rake": "Tejas Sleeper LHB",
            "return": "12951",
            "priority": 1,
            "corridor": "MMCT-ADI",
            "stops": [
                {"code": "ADI", "arr": None, "dep": "04:30", "halt": 0, "pf": "3"},
                {"code": "BRC", "arr": "05:58", "dep": "06:08", "halt": 10, "pf": "3"},
                {"code": "ST", "arr": "07:31", "dep": "07:36", "halt": 5, "pf": "4"},
                {"code": "BVI", "arr": "09:40", "dep": "09:42", "halt": 2, "pf": "7"},
                {"code": "MMCT", "arr": "10:05", "dep": None, "halt": 0, "pf": "2"}
            ]
        },
        # 7. 19015 Saurashtra Express (Passenger / Slower Express) [DOWN - overtakes target]
        {
            "number": "19015",
            "name": "Dadar – Porbandar Saurashtra Express",
            "category": "Mail/Express",
            "orig": "MMCT",
            "dest": "ADI",
            "days": "1111111",
            "speed": 55.0,
            "max_speed": 110,
            "rake": "ICF",
            "return": "19016",
            "priority": 4,
            "corridor": "MMCT-ADI",
            "stops": [
                {"code": "MMCT", "arr": None, "dep": "05:40", "halt": 0, "pf": "3"},
                {"code": "BVI", "arr": "06:18", "dep": "06:21", "halt": 3, "pf": "6"},
                {"code": "PLG", "arr": "07:15", "dep": "07:18", "halt": 3, "pf": "1"},
                {"code": "DRD", "arr": "07:48", "dep": "07:50", "halt": 2, "pf": "1"},
                {"code": "VAPI", "arr": "08:35", "dep": "08:55", "halt": 20, "pf": "3"}, # Looped at Vapi!
                {"code": "BL", "arr": "09:25", "dep": "09:30", "halt": 5, "pf": "2"},
                {"code": "NVS", "arr": "10:05", "dep": "10:07", "halt": 2, "pf": "1"},
                {"code": "ST", "arr": "10:45", "dep": "10:55", "halt": 10, "pf": "2"},
                {"code": "AKV", "arr": "11:42", "dep": "11:44", "halt": 2, "pf": "2"},
                {"code": "BH", "arr": "11:58", "dep": "12:00", "halt": 2, "pf": "3"},
                {"code": "BRC", "arr": "13:10", "dep": "13:30", "halt": 20, "pf": "4"},
                {"code": "ANND", "arr": "14:10", "dep": "14:12", "halt": 2, "pf": "3"},
                {"code": "ND", "arr": "14:32", "dep": "14:34", "halt": 2, "pf": "2"},
                {"code": "ADI", "arr": "15:45", "dep": None, "halt": 0, "pf": "4"}
            ]
        },
        # 8. BOXN-WR-40291 (Freight Coal Rake) [DOWN]
        {
            "number": "BOXN-40291",
            "name": "JNPT Container / Goods Freight Fast Shuttle",
            "category": "Freight",
            "orig": "MMCT",
            "dest": "ST",
            "days": "1111111",
            "speed": 60.0,
            "max_speed": 75,
            "rake": "BOXNHL Rake",
            "return": None,
            "priority": 5,
            "corridor": "MMCT-ST",
            "stops": [
                {"code": "MMCT", "arr": None, "dep": "07:00", "halt": 0, "pf": "G-1"},
                {"code": "BVI", "arr": "07:45", "dep": "07:45", "halt": 0, "pf": "G-1"},
                {"code": "DRD", "arr": "09:30", "dep": "09:55", "halt": 25, "pf": "Loop-1"}, # Detention on loop line
                {"code": "VAPI", "arr": "10:45", "dep": "10:45", "halt": 0, "pf": "Through"},
                {"code": "BL", "arr": "11:30", "dep": "11:50", "halt": 20, "pf": "Yard-2"},
                {"code": "ST", "arr": "13:15", "dep": None, "halt": 0, "pf": "Goods Yard"}
            ]
        },
        # 9. 12123 Deccan Queen Express (Mumbai CSMT -> Pune) [DOWN]
        {
            "number": "12123",
            "name": "Mumbai CSMT – Pune Deccan Queen Superfast Express",
            "category": "Superfast",
            "orig": "CSMT",
            "dest": "PUNE",
            "days": "1111111",
            "speed": 85.0,
            "max_speed": 110,
            "rake": "LHB Dining Car",
            "return": "12124",
            "priority": 2,
            "corridor": "CSMT-PUNE",
            "stops": [
                {"code": "CSMT", "arr": None, "dep": "17:10", "halt": 0, "pf": "8"},
                {"code": "KYN", "arr": "18:08", "dep": "18:10", "halt": 2, "pf": "5"},
                {"code": "KJT", "arr": "18:48", "dep": "18:50", "halt": 2, "pf": "1"},
                {"code": "LNL", "arr": "19:28", "dep": "19:30", "halt": 2, "pf": "1"},
                {"code": "SVJR", "arr": "20:09", "dep": "20:10", "halt": 1, "pf": "1"},
                {"code": "PUNE", "arr": "20:25", "dep": None, "halt": 0, "pf": "5"}
            ]
        },
        # 10. 12124 Deccan Queen Express (Pune -> Mumbai CSMT) [UP]
        {
            "number": "12124",
            "name": "Pune – Mumbai CSMT Deccan Queen Superfast Express",
            "category": "Superfast",
            "orig": "PUNE",
            "dest": "CSMT",
            "days": "1111111",
            "speed": 85.0,
            "max_speed": 110,
            "rake": "LHB Dining Car",
            "return": "12123",
            "priority": 2,
            "corridor": "CSMT-PUNE",
            "stops": [
                {"code": "PUNE", "arr": None, "dep": "07:15", "halt": 0, "pf": "5"},
                {"code": "SVJR", "arr": "07:22", "dep": "07:23", "halt": 1, "pf": "2"},
                {"code": "LNL", "arr": "08:18", "dep": "08:20", "halt": 2, "pf": "2"},
                {"code": "KJT", "arr": "09:03", "dep": "09:05", "halt": 2, "pf": "2"},
                {"code": "DR", "arr": "10:03", "dep": "10:05", "halt": 2, "pf": "6"},
                {"code": "CSMT", "arr": "10:25", "dep": None, "halt": 0, "pf": "8"}
            ]
        },
        # 11. 22225 Vande Bharat Express (Mumbai CSMT -> Pune/Solapur) [DOWN]
        {
            "number": "22225",
            "name": "Mumbai CSMT – Solapur Vande Bharat Express",
            "category": "Vande Bharat",
            "orig": "CSMT",
            "dest": "PUNE",
            "days": "1111101",
            "speed": 95.0,
            "max_speed": 110,
            "rake": "Trainset-18",
            "return": "22226",
            "priority": 1,
            "corridor": "CSMT-PUNE",
            "stops": [
                {"code": "CSMT", "arr": None, "dep": "16:05", "halt": 0, "pf": "9"},
                {"code": "DR", "arr": "16:15", "dep": "16:17", "halt": 2, "pf": "5"},
                {"code": "TNA", "arr": "16:33", "dep": "16:35", "halt": 2, "pf": "5"},
                {"code": "KYN", "arr": "16:53", "dep": "16:55", "halt": 2, "pf": "5"},
                {"code": "PUNE", "arr": "19:10", "dep": "19:15", "halt": 5, "pf": "2"}
            ]
        },
        # 12. 11007 Deccan Express (Mumbai CSMT -> Pune) [DOWN]
        {
            "number": "11007",
            "name": "Mumbai CSMT – Pune Deccan Express (Vistadome)",
            "category": "Mail/Express",
            "orig": "CSMT",
            "dest": "PUNE",
            "days": "1111111",
            "speed": 62.0,
            "max_speed": 110,
            "rake": "LHB Vistadome",
            "return": "11008",
            "priority": 3,
            "corridor": "CSMT-PUNE",
            "stops": [
                {"code": "CSMT", "arr": None, "dep": "07:00", "halt": 0, "pf": "7"},
                {"code": "DR", "arr": "07:11", "dep": "07:13", "halt": 2, "pf": "5"},
                {"code": "TNA", "arr": "07:33", "dep": "07:35", "halt": 2, "pf": "5"},
                {"code": "KYN", "arr": "07:53", "dep": "07:55", "halt": 2, "pf": "5"},
                {"code": "KJT", "arr": "08:41", "dep": "08:43", "halt": 2, "pf": "1"},
                {"code": "KAD", "arr": "09:28", "dep": "09:30", "halt": 2, "pf": "1"},
                {"code": "LNL", "arr": "09:38", "dep": "09:40", "halt": 2, "pf": "1"},
                {"code": "TGN", "arr": "10:13", "dep": "10:15", "halt": 2, "pf": "1"},
                {"code": "CCH", "arr": "10:31", "dep": "10:32", "halt": 1, "pf": "1"},
                {"code": "SVJR", "arr": "10:44", "dep": "10:45", "halt": 1, "pf": "1"},
                {"code": "PUNE", "arr": "11:05", "dep": None, "halt": 0, "pf": "3"}
            ]
        },
        # 13. 22221 Rajdhani Express (CSMT -> Nizamuddin via Nashik, Bhusawal)
        {
            "number": "22221",
            "name": "Mumbai CSMT – Hazrat Nizamuddin Rajdhani Express",
            "category": "Rajdhani",
            "orig": "CSMT",
            "dest": "BSL",
            "days": "1111111",
            "speed": 105.0,
            "max_speed": 130,
            "rake": "Tejas LHB",
            "return": "22222",
            "priority": 1,
            "corridor": "BSL-NK",
            "stops": [
                {"code": "CSMT", "arr": None, "dep": "16:00", "halt": 0, "pf": "18"},
                {"code": "KYN", "arr": "16:43", "dep": "16:45", "halt": 2, "pf": "4"},
                {"code": "KSRA", "arr": "17:40", "dep": "17:42", "halt": 2, "pf": "1"},
                {"code": "IGP", "arr": "18:08", "dep": "18:10", "halt": 2, "pf": "2"},
                {"code": "NK", "arr": "18:47", "dep": "18:50", "halt": 3, "pf": "2"},
                {"code": "JL", "arr": "21:43", "dep": "21:45", "halt": 2, "pf": "3"},
                {"code": "BSL", "arr": "22:15", "dep": "22:20", "halt": 5, "pf": "4"}
            ]
        },
        # 14. 22222 Rajdhani Express (Hazrat Nizamuddin -> CSMT via Bhusawal, Nashik)
        {
            "number": "22222",
            "name": "Hazrat Nizamuddin – Mumbai CSMT Rajdhani Express",
            "category": "Rajdhani",
            "orig": "BSL",
            "dest": "CSMT",
            "days": "1111111",
            "speed": 105.0,
            "max_speed": 130,
            "rake": "Tejas LHB",
            "return": "22221",
            "priority": 1,
            "corridor": "NK-CSMT",
            "stops": [
                {"code": "BSL", "arr": None, "dep": "05:45", "halt": 0, "pf": "4"},
                {"code": "JL", "arr": "06:13", "dep": "06:15", "halt": 2, "pf": "2"},
                {"code": "NK", "arr": "09:12", "dep": "09:15", "halt": 3, "pf": "3"},
                {"code": "IGP", "arr": "10:10", "dep": "10:12", "halt": 2, "pf": "3"},
                {"code": "KSRA", "arr": "10:38", "dep": "10:40", "halt": 2, "pf": "2"},
                {"code": "KYN", "arr": "11:38", "dep": "11:40", "halt": 2, "pf": "7"},
                {"code": "CSMT", "arr": "12:35", "dep": None, "halt": 0, "pf": "18"}
            ]
        }
    ]

    for t_data in trains_data:
        orig_s = stn_objs[t_data["orig"]]
        dest_s = stn_objs[t_data["dest"]]
        train_obj = Train(
            train_number=t_data["number"],
            train_name=t_data["name"],
            train_category=t_data["category"],
            origin_station_id=orig_s.id,
            destination_station_id=dest_s.id,
            operating_days=t_data["days"],
            scheduled_speed_kmh=t_data["speed"],
            max_speed_kmh=t_data["max_speed"],
            rake_type=t_data["rake"],
            return_train_number=t_data["return"],
            priority=t_data["priority"],
            total_distance_km=0.0
        )
        db.add(train_obj)
        db.flush()

        for seq, s_stop in enumerate(t_data["stops"], start=1):
            stn = stn_objs[s_stop["code"]]
            stop_obj = TrainStop(
                train_id=train_obj.id,
                station_id=stn.id,
                sequence_number=seq,
                arrival_time=s_stop["arr"],
                departure_time=s_stop["dep"],
                halt_duration_minutes=s_stop["halt"],
                platform_number=s_stop["pf"],
                is_through_pass=(s_stop["halt"] == 0 and bool(s_stop["arr"]))
            )
            db.add(stop_obj)
        db.flush()

    # 8. Seed Realistic Station Yard Events
    stn_vapi = stn_objs["VAPI"]
    stn_st = stn_objs["ST"]
    stn_brc = stn_objs["BRC"]
    stn_mmct = stn_objs["MMCT"]
    stn_pune = stn_objs["PUNE"]
    stn_drd = stn_objs["DRD"]

    t_19015 = db.query(Train).filter(Train.train_number == "19015").first()
    t_boxn = db.query(Train).filter(Train.train_number == "BOXN-40291").first()
    t_20901 = db.query(Train).filter(Train.train_number == "20901").first()

    yard_records = [
        StationYardEvent(
            station_id=stn_vapi.id,
            train_id=t_19015.id if t_19015 else None,
            event_category="Loop line traffic",
            track_number="Loop-3",
            entry_time="08:35",
            exit_time="08:55",
            duration_minutes=20,
            shunting_details="Detained on Loop-3 to grant precedence to 12009 Shatabdi Express",
            status="Completed",
            verification_status="Verified"
        ),
        StationYardEvent(
            station_id=stn_drd.id,
            train_id=t_boxn.id if t_boxn else None,
            event_category="Loop line traffic",
            track_number="Up Goods Loop",
            entry_time="09:30",
            exit_time="09:55",
            duration_minutes=25,
            shunting_details="Container freight rake looped for section precedence clearance",
            status="Completed",
            verification_status="Verified"
        ),
        StationYardEvent(
            station_id=stn_st.id,
            train_id=t_20901.id if t_20901 else None,
            event_category="Platform traffic",
            track_number="PF-1",
            entry_time="08:53",
            exit_time="08:58",
            duration_minutes=5,
            shunting_details="Scheduled passenger commercial halt & crew touch verification",
            status="Completed",
            verification_status="Verified"
        ),
        StationYardEvent(
            station_id=stn_brc.id,
            train_id=None,
            event_category="Shunting records",
            track_number="Shunting Neck S-2",
            entry_time="11:15",
            exit_time="11:45",
            duration_minutes=30,
            shunting_details="WAP-7 Loco #30415 detachment and stabling at Electric Loco Shed",
            status="Completed",
            verification_status="Verified"
        ),
        StationYardEvent(
            station_id=stn_brc.id,
            train_id=None,
            event_category="Yard traffic",
            track_number="Sorting Yard Track 4",
            entry_time="12:00",
            exit_time="13:30",
            duration_minutes=90,
            shunting_details="Rake examination and brake continuity testing by TXR team",
            status="Completed",
            verification_status="Verified"
        ),
        StationYardEvent(
            station_id=stn_mmct.id,
            train_id=None,
            event_category="Siding traffic",
            track_number="Washing Siding Line 2",
            entry_time="14:00",
            exit_time="16:00",
            duration_minutes=120,
            shunting_details="Coach watering, mechanized cleaning & pit-line primary maintenance",
            status="Completed",
            verification_status="Verified"
        ),
        StationYardEvent(
            station_id=stn_pune.id,
            train_id=None,
            event_category="Through traffic",
            track_number="Through Line 3",
            entry_time="15:10",
            exit_time="15:14",
            duration_minutes=4,
            shunting_details="Empty coaching rake transfer through to Ghorpadi Yard",
            status="Completed",
            verification_status="Verified"
        )
    ]
    db.add_all(yard_records)
    db.flush()

    # 9. Seed Hourly Corridor Traffic Records for Congestion & Bottleneck Analysis
    corr_mmct_adi = corridor_objs["MMCT-ADI"]
    corr_csmt_pune = corridor_objs["CSMT-PUNE"]

    traffic_entries = []
    # 24 hours of traffic distribution for MMCT-ADI
    hourly_train_counts = [2, 1, 1, 2, 4, 7, 9, 8, 7, 6, 5, 5, 4, 6, 8, 9, 10, 8, 7, 6, 5, 4, 3, 2]
    for hr, count in enumerate(hourly_train_counts):
        p_count = max(1, int(count * 0.75))
        f_count = count - p_count
        congestion = min(0.98, round(count / 11.0, 2))
        avg_spd = round(105.0 - (congestion * 35.0), 1)

        traffic_entries.append(
            TrafficRecord(
                corridor_id=corr_mmct_adi.id,
                station_id=stn_st.id,
                record_date="2026-11-16",
                hour_of_day=hr,
                total_trains=count,
                passenger_trains=p_count,
                freight_trains=f_count,
                average_speed_kmh=avg_spd,
                congestion_index=congestion,
                verification_status="Verified"
            )
        )
    db.add_all(traffic_entries)
    db.commit()

    # 10. Automatically run crossing and overtaking detection engines to populate verified events
    from app.services.crossing_engine import CrossingEngine
    from app.services.overtaking_engine import OvertakingEngine

    for corr in db.query(Corridor).all():
        CrossingEngine.detect_crossings_for_corridor(db, corr.id, "2026-11-16", persist=True)
        OvertakingEngine.detect_overtakings_for_corridor(db, corr.id, "2026-11-16", persist=True)

    logger.info("Indian Railways Data Seeding & Pre-computation Completed Successfully!")
