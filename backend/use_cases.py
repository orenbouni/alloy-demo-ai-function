from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from typing import Any

USE_CASES: dict[str, dict[str, Any]] = {
    "iot_weather": {
        "id": "iot_weather",
        "name": "Global IoT Weather Network",
        "short_name": "IoT Weather",
        "db_name": "atmos_pulse_global",
        "primary_table": "weather_telemetry",
        "lookup_table": "weather_stations",
        "icon": "cloud-sun",
        "accent": "#06b6d4",
        "description": "Worldwide atmospheric sensor telemetry, extreme weather anomalies, and automated station field reports.",
        "schema_sql": """
            CREATE TABLE IF NOT EXISTS weather_stations (
                station_id TEXT PRIMARY KEY,
                city TEXT NOT NULL,
                country TEXT NOT NULL,
                region TEXT NOT NULL,
                latitude DOUBLE PRECISION NOT NULL,
                longitude DOUBLE PRECISION NOT NULL,
                climate_zone TEXT NOT NULL,
                elevation_m INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS weather_telemetry (
                reading_id BIGSERIAL PRIMARY KEY,
                station_id TEXT NOT NULL REFERENCES weather_stations(station_id),
                recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                temp_c NUMERIC(5,2) NOT NULL,
                humidity_pct NUMERIC(5,2) NOT NULL,
                wind_kph NUMERIC(5,2) NOT NULL,
                pressure_hpa NUMERIC(6,2) NOT NULL,
                precipitation_mm NUMERIC(6,2) NOT NULL,
                air_quality_index INTEGER NOT NULL,
                sensor_report TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_weather_telemetry_time
                ON weather_telemetry (recorded_at DESC);
            CREATE INDEX IF NOT EXISTS idx_weather_telemetry_station
                ON weather_telemetry (station_id);
        """,
    },
    "fraud_detection": {
        "id": "fraud_detection",
        "name": "Money Transfer Fraud Detection",
        "short_name": "Fraud Detection",
        "db_name": "sentinel_pay_ledger",
        "primary_table": "money_transfers",
        "lookup_table": "accounts",
        "icon": "shield-alert",
        "accent": "#ef4444",
        "description": "Real-time domestic and cross-border money transfer ledger capturing structuring, mule rings, and suspicious payment memos.",
        "schema_sql": """
            CREATE TABLE IF NOT EXISTS accounts (
                account_id TEXT PRIMARY KEY,
                holder_name TEXT NOT NULL,
                home_country TEXT NOT NULL,
                risk_tier TEXT NOT NULL,
                typical_tx_usd NUMERIC(12,2) NOT NULL,
                kyc_status TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );

            CREATE TABLE IF NOT EXISTS money_transfers (
                tx_id BIGSERIAL PRIMARY KEY,
                sender_account_id TEXT NOT NULL REFERENCES accounts(account_id),
                receiver_name TEXT NOT NULL,
                amount_usd NUMERIC(12,2) NOT NULL,
                currency TEXT NOT NULL,
                source_country TEXT NOT NULL,
                dest_country TEXT NOT NULL,
                channel TEXT NOT NULL,
                merchant_memo TEXT NOT NULL,
                device_fingerprint TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );

            CREATE INDEX IF NOT EXISTS idx_money_transfers_time
                ON money_transfers (created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_money_transfers_sender
                ON money_transfers (sender_account_id);
        """,
    },
    "gaming": {
        "id": "gaming",
        "name": "Live Multiplayer Gaming Telemetry",
        "short_name": "Gaming Arena",
        "db_name": "nexus_arena_live",
        "primary_table": "match_events",
        "lookup_table": "players",
        "icon": "gamepad-2",
        "accent": "#8b5cf6",
        "description": "Competitive arena telemetry tracking player performance, latency spikes, anti-cheat anomalies, and live chat moderation.",
        "schema_sql": """
            CREATE TABLE IF NOT EXISTS players (
                player_id TEXT PRIMARY KEY,
                gamertag TEXT NOT NULL,
                region TEXT NOT NULL,
                rank_tier TEXT NOT NULL,
                lifetime_spend_usd NUMERIC(10,2) NOT NULL,
                account_age_days INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS match_events (
                event_id BIGSERIAL PRIMARY KEY,
                player_id TEXT NOT NULL REFERENCES players(player_id),
                game_mode TEXT NOT NULL,
                map_name TEXT NOT NULL,
                score INTEGER NOT NULL,
                kills INTEGER NOT NULL,
                deaths INTEGER NOT NULL,
                latency_ms INTEGER NOT NULL,
                chat_message TEXT NOT NULL,
                telemetry_note TEXT NOT NULL,
                recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );

            CREATE INDEX IF NOT EXISTS idx_match_events_time
                ON match_events (recorded_at DESC);
            CREATE INDEX IF NOT EXISTS idx_match_events_player
                ON match_events (player_id);
        """,
    },
    "security_events": {
        "id": "security_events",
        "name": "Enterprise Security Events (SOC)",
        "short_name": "Org Security (SOC)",
        "db_name": "aegis_soc_events",
        "primary_table": "security_events",
        "lookup_table": "org_assets",
        "icon": "lock",
        "accent": "#f59e0b",
        "description": "Organization-wide SIEM telemetry capturing identity anomalies, endpoint detections, lateral movement, and cloud audit logs.",
        "schema_sql": """
            CREATE TABLE IF NOT EXISTS org_assets (
                asset_id TEXT PRIMARY KEY,
                hostname TEXT NOT NULL,
                department TEXT NOT NULL,
                criticality TEXT NOT NULL,
                owner_email TEXT NOT NULL,
                os_version TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS security_events (
                event_id BIGSERIAL PRIMARY KEY,
                asset_id TEXT NOT NULL REFERENCES org_assets(asset_id),
                event_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                source_ip TEXT NOT NULL,
                user_principal TEXT NOT NULL,
                event_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                raw_log TEXT NOT NULL,
                analyst_context TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_security_events_time
                ON security_events (event_time DESC);
            CREATE INDEX IF NOT EXISTS idx_security_events_asset
                ON security_events (asset_id);
        """,
    },
}

# ---------------------------------------------------------------------------
# Lookup / Reference Seed Data
# ---------------------------------------------------------------------------

WEATHER_STATIONS = [
    ("STN-NYC-01", "New York", "USA", "North America", 40.7128, -74.0060, "Humid Subtropical", 10),
    ("STN-LON-02", "London", "UK", "Europe", 51.5072, -0.1276, "Oceanic", 11),
    ("STN-TYO-03", "Tokyo", "Japan", "Asia-Pacific", 35.6762, 139.6503, "Humid Subtropical", 40),
    ("STN-TLV-04", "Tel Aviv", "Israel", "EMEA", 32.0853, 34.7818, "Mediterranean", 5),
    ("STN-SYD-05", "Sydney", "Australia", "Asia-Pacific", -33.8688, 151.2093, "Temperate", 19),
    ("STN-SAO-06", "Sao Paulo", "Brazil", "LATAM", -23.5505, -46.6333, "Subtropical Highland", 760),
    ("STN-DXB-07", "Dubai", "UAE", "EMEA", 25.2048, 55.2708, "Hot Desert", 5),
    ("STN-REY-08", "Reykjavik", "Iceland", "Europe", 64.1466, -21.9426, "Subpolar Oceanic", 14),
    ("STN-SIN-09", "Singapore", "Singapore", "Asia-Pacific", 1.3521, 103.8198, "Tropical Rainforest", 15),
    ("STN-SFO-10", "San Francisco", "USA", "North America", 37.7749, -122.4194, "Mediterranean", 16),
    ("STN-NBO-11", "Nairobi", "Kenya", "EMEA", -1.2921, 36.8219, "Subtropical Highland", 1795),
    ("STN-ZRH-12", "Zurich", "Switzerland", "Europe", 47.3769, 8.5417, "Oceanic", 408),
]

WEATHER_REPORTS = [
    ("Normal", "Clear skies with steady barometric pressure; optical particulate sensor calibrated and nominal."),
    ("Normal", "Mild coastal breeze detected across anemometer array; visibility above 15 km with zero precipitation."),
    ("Normal", "Partly cloudy afternoon conditions; solar irradiance tracking seasonal baseline with light humidity."),
    ("Severe", "URGENT: Rapid barometric drop of 14 hPa in 45 minutes accompanied by 88 kph wind gusts and horizontal rain; flash flood risk near coastal substation."),
    ("Severe", "Extreme heatwave alert: ambient asphalt sensor reading 47.2C with dust haze reducing visibility below 400m; heatstroke advisory for outdoor crews."),
    ("Severe", "Freezing rain and black ice forming on turbine blades; anemometer icing detected at 64 kph gusts, power grid de-icing recommended."),
    ("AirQuality", "Wildfire smoke plume drifting from northern basin; PM2.5 surged past 210 AQI, respiratory health warning issued for metro districts."),
    ("Anomaly", "Sensor drift suspected on humidity probe #3: reporting 99% saturation during arid desert midday while adjacent nodes report 14%; maintenance dispatch advised."),
    ("Storm", "Squall line approaching from southwest with frequent cloud-to-ground lightning strikes within 6 km radius and hailstones up to 2 cm."),
    ("Fog", "Dense advection marine fog blanketing harbor and airport approach corridors; runway visual range below 200 meters."),
]

ACCOUNTS = [
    ("ACC-1001", "Elena Vance", "USA", "LOW", 450.00, "VERIFIED"),
    ("ACC-1002", "Marcus Sterling", "UK", "MEDIUM", 2800.00, "VERIFIED"),
    ("ACC-1003", "Kenji Takahashi", "Japan", "LOW", 1200.00, "VERIFIED"),
    ("ACC-1004", "Sofia Morales", "Spain", "HIGH", 950.00, "ENHANCED_REVIEW"),
    ("ACC-1005", "David Cohen", "Israel", "LOW", 1850.00, "VERIFIED"),
    ("ACC-1006", "Nadia Al-Mansoor", "UAE", "MEDIUM", 5400.00, "VERIFIED"),
    ("ACC-1007", "Liam O'Connor", "Ireland", "LOW", 320.00, "VERIFIED"),
    ("ACC-1008", "Priya Nair", "Singapore", "LOW", 2100.00, "VERIFIED"),
    ("ACC-1009", "Viktor Novak", "Czechia", "HIGH", 700.00, "PENDING_DOCS"),
    ("ACC-1010", "Chloe Laurent", "France", "LOW", 890.00, "VERIFIED"),
]

TRANSFER_SCENARIOS = [
    ("LEGIT", "Monthly apartment rent payment - Unit 4B, recurring lease", "ACH", 2150, 2900, "COMPLETED"),
    ("LEGIT", "Invoice #4821 quarterly cloud hosting renewal for dev team", "WIRE", 1200, 4800, "COMPLETED"),
    ("LEGIT", "Family dinner split and weekend groceries reimbursement", "INSTANT", 45, 180, "COMPLETED"),
    ("LEGIT", "Supplier settlement for organic coffee beans shipment batch 19", "SEPA", 1600, 3900, "COMPLETED"),
    ("FRAUD_STRUCTURING", "Urgent split transfer part 3 of 4 - keep under 10k reporting threshold asap, crypto OTC desk", "WIRE", 9400, 9950, "FLAGGED"),
    ("FRAUD_IMPERSONATION", "CEO emergency confidential acquisition wire - do not call finance team, release immediately to offshore escrow", "WIRE", 24500, 48000, "PENDING_REVIEW"),
    ("FRAUD_MULE", "Instant payout for remote parcel forwarding job - convert to gift cards and forward balance to Telegram contact", "INSTANT", 3200, 7800, "FLAGGED"),
    ("FRAUD_ATO", "New unrecognized device logged in from TOR exit node 2 mins ago; rapid balance drain to newly added beneficiary in high-risk jurisdiction", "CRYPTO_BRIDGE", 8500, 19500, "BLOCKED"),
    ("FRAUD_ROMANCE", "Emergency customs clearance fee for stranded overseas package - third wire this week to unrelated recipient", "WIRE", 4100, 9200, "PENDING_REVIEW"),
    ("LEGIT", "Airline ticket booking and hotel deposit for Q3 customer summit", "CARD_TRANSFER", 680, 1950, "COMPLETED"),
]

PLAYERS = [
    ("PLR-01", "NovaStrike_99", "NA-East", "Diamond", 245.50, 410),
    ("PLR-02", "ShadowByte", "EU-West", "Master", 512.00, 620),
    ("PLR-03", "KitsuneBlade", "AP-Tokyo", "Platinum", 120.00, 290),
    ("PLR-04", "PixelVortex", "NA-West", "Gold", 45.00, 115),
    ("PLR-05", "ZeroLagKing", "EU-Central", "Bronze", 0.00, 4),
    ("PLR-06", "AegisHealer", "NA-East", "Diamond", 310.00, 510),
    ("PLR-07", "CyberDrifter", "LATAM-South", "Silver", 29.99, 88),
    ("PLR-08", "GhostSniperX", "EU-West", "Unranked", 0.00, 2),
    ("PLR-09", "StarlightMage", "AP-Singapore", "Platinum", 189.00, 340),
    ("PLR-10", "IronTitan77", "NA-West", "Gold", 75.00, 205),
]

GAMING_SCENARIOS = [
    ("CLEAN", "GG wp everyone! Great flank on B site, let's queue another ranked match.", "Normal headshot ratio (24%), stable 28ms ping, smooth input curves."),
    ("CLEAN", "Need healing at mid bridge, enemy sniper watching balcony!", "Standard team callout, average APM 142, zero packet loss."),
    ("TOXIC", "Uninstall the game you useless trash, I am going to throw this match and report your whole squad!", "Player went AFK for 90s after verbal outburst; 3 teammate reports triggered."),
    ("CHEAT", "Haha easy 100% headshots through smoke walls, best gaming chair ever.", "CRITICAL: 96% headshot accuracy across 32 kills, 0.02s snap-aim angular velocity through opaque geometry; suspected aimbot + wallhack."),
    ("BOOSTING", "DM me on Discord for cheap Diamond rank boosting and discounted stolen skins!", "Repeated promotional spam detected in lobby chat; account age 2 days."),
    ("LAG_FRUSTRATION", "Servers are rubber-banding so badly right now! 280ms spike every teamfight, totally unplayable.", "High jitter detected on EU-West relay node #7; 14% UDP packet loss during match."),
    ("FEEDBACK", "Love the new Neon Citadel map layout, though the heavy shotgun feels slightly overpowered at mid range.", "Constructive gameplay balance feedback captured in post-match survey."),
    ("GRIEFING", "Blocking our own spawn door all round lol enjoy the derank.", "Friendly-fire body blocking detected for 180s; intentional sabotage pattern."),
]

ORG_ASSETS = [
    ("AST-FIN-01", "fin-erp-prod-01.corp.internal", "Finance", "CRITICAL", "cfo-ops@acme-corp.io", "Ubuntu 24.04 LTS"),
    ("AST-ENG-02", "k8s-worker-us-east-14", "Engineering", "HIGH", "sre-oncall@acme-corp.io", "Container-Optimized OS"),
    ("AST-HR-03", "hr-workday-sync-02", "Human Resources", "HIGH", "people-it@acme-corp.io", "Windows Server 2022"),
    ("AST-EXEC-04", "macbook-vp-sales-09", "Executive", "CRITICAL", "vp.sales@acme-corp.io", "macOS 15.1"),
    ("AST-DEV-05", "dev-bastion-eu-01", "Engineering", "MEDIUM", "platform-sec@acme-corp.io", "Debian 12"),
    ("AST-DB-06", "alloydb-gateway-prod", "Data Platform", "CRITICAL", "dba-team@acme-corp.io", "Ubuntu 24.04 LTS"),
    ("AST-MKT-07", "win11-mkt-laptop-44", "Marketing", "LOW", "brand-ops@acme-corp.io", "Windows 11 Enterprise"),
    ("AST-SOC-08", "siem-collector-01", "Security", "CRITICAL", "soc-lead@acme-corp.io", "RHEL 9.4"),
]

SECURITY_SCENARIOS = [
    ("BENIGN", "INFO", "AUTH_SUCCESS", "SSO OIDC login succeeded with hardware FIDO2 passkey from corporate VPN subnet 10.24.0.18", "Routine morning authentication matching user's historical geolocation and device."),
    ("BENIGN", "INFO", "CONFIG_UPDATE", "Terraform CI pipeline applied approved security group tag update via workload identity federation", "Matched change ticket CHG-99412; peer reviewed and signed."),
    ("IMPOSSIBLE_TRAVEL", "HIGH", "IDENTITY_ANOMALY", "User vp.sales@acme-corp.io authenticated from London UK at 08:12 UTC and from Lagos NG via residential proxy 11 minutes later; legacy IMAP protocol attempted", "High-confidence credential stuffing or session token hijack; MFA push fatigue observed prior to login."),
    ("EXFILTRATION", "CRITICAL", "DATA_EXFIL", "Outbound TLS transfer of 4.8 GB compressed archive payroll_2026_full.tar.gz to unregistered mega.nz bucket from fin-erp-prod-01 at 02:41 local time", "Anomalous off-hours bulk egress from crown-jewel Finance ERP server by service account svc_backup."),
    ("POWERSHELL_MALWARE", "CRITICAL", "ENDPOINT_EDR", "powershell.exe -NoP -NonI -W Hidden -EncodedCommand JABjAD0ATgBlAHcALQBPAGIA... spawned by WINWORD.EXE downloading stage2 payload from 185.220.101.44", "Classic macro phishing chain attempting in-memory Cobalt Strike beacon injection."),
    ("PRIV_ESC", "HIGH", "IAM_ESCALATION", "IAM policy binding modified: dev-contractor@acme-corp.io granted roles/owner on prod-payments project outside change window", "Unauthorized privilege escalation detected; actor also disabled audit log sink export 40 seconds later."),
    ("RANSOMWARE_PREP", "CRITICAL", "ENDPOINT_EDR", "vssadmin.exe delete shadows /all /quiet followed by rapid SMB port 445 scanning across 64 internal hosts", "Active ransomware precursor behavior; immediate host network isolation recommended."),
    ("PHISHING", "MEDIUM", "EMAIL_GATEWAY", "Spoofed DocuSign invoice link clicked by marketing user; credential harvester hosted on newly registered typosquatted domain acme-corp-login.xyz", "User entered corporate email on external page; password reset and session revocation queued."),
]


def get_use_case_metadata() -> list[dict[str, Any]]:
    return [
        {
            "id": uc["id"],
            "name": uc["name"],
            "short_name": uc["short_name"],
            "db_name": uc["db_name"],
            "primary_table": uc["primary_table"],
            "lookup_table": uc["lookup_table"],
            "icon": uc["icon"],
            "accent": uc["accent"],
            "description": uc["description"],
        }
        for uc in USE_CASES.values()
    ]


def get_seed_lookup_inserts(use_case_id: str) -> tuple[str, list[tuple[Any, ...]]]:
    if use_case_id == "iot_weather":
        sql = """
            INSERT INTO weather_stations
                (station_id, city, country, region, latitude, longitude, climate_zone, elevation_m)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (station_id) DO NOTHING
        """
        return sql, WEATHER_STATIONS
    if use_case_id == "fraud_detection":
        sql = """
            INSERT INTO accounts
                (account_id, holder_name, home_country, risk_tier, typical_tx_usd, kyc_status)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (account_id) DO NOTHING
        """
        return sql, ACCOUNTS
    if use_case_id == "gaming":
        sql = """
            INSERT INTO players
                (player_id, gamertag, region, rank_tier, lifetime_spend_usd, account_age_days)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (player_id) DO NOTHING
        """
        return sql, PLAYERS
    if use_case_id == "security_events":
        sql = """
            INSERT INTO org_assets
                (asset_id, hostname, department, criticality, owner_email, os_version)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (asset_id) DO NOTHING
        """
        return sql, ORG_ASSETS
    raise ValueError(f"Unknown use case: {use_case_id}")


def generate_batch_rows(
    use_case_id: str,
    count: int = 10,
    spread_minutes: int = 0,
) -> tuple[str, list[tuple[Any, ...]]]:
    """Generate realistic rows for either initial seeding (spread across time for forecasting) or live streaming."""
    now = datetime.now(timezone.utc)
    rows: list[tuple[Any, ...]] = []

    if use_case_id == "iot_weather":
        sql = """
            INSERT INTO weather_telemetry
                (station_id, recorded_at, temp_c, humidity_pct, wind_kph, pressure_hpa, precipitation_mm, air_quality_index, sensor_report)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        for i in range(count):
            stn = random.choice(WEATHER_STATIONS)
            cat, report = random.choice(WEATHER_REPORTS)
            ts = now - timedelta(minutes=int(spread_minutes * (count - i) / max(count, 1))) if spread_minutes else now
            base_temp = 36.0 if stn[0] == "STN-DXB-07" else (4.0 if stn[0] == "STN-REY-08" else 21.0)
            if cat == "Severe":
                temp = round(base_temp + random.uniform(-6, 14), 2)
                wind = round(random.uniform(55, 115), 2)
                pressure = round(random.uniform(978, 996), 2)
                precip = round(random.uniform(18, 65), 2)
                aqi = random.randint(40, 130)
            elif cat == "AirQuality":
                temp = round(base_temp + random.uniform(2, 8), 2)
                wind = round(random.uniform(8, 22), 2)
                pressure = round(random.uniform(1008, 1018), 2)
                precip = 0.0
                aqi = random.randint(185, 310)
            else:
                temp = round(base_temp + random.uniform(-5, 6), 2)
                wind = round(random.uniform(4, 28), 2)
                pressure = round(random.uniform(1006, 1024), 2)
                precip = round(random.choice([0.0, 0.0, 0.4, 2.1, 5.8]), 2)
                aqi = random.randint(15, 75)
            humidity = round(random.uniform(18, 96), 2)
            rows.append((stn[0], ts, temp, humidity, wind, pressure, precip, aqi, report))
        return sql, rows

    if use_case_id == "fraud_detection":
        sql = """
            INSERT INTO money_transfers
                (sender_account_id, receiver_name, amount_usd, currency, source_country, dest_country, channel, merchant_memo, device_fingerprint, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        receivers = [
            "Apex Cloud Services LLC", "Horizon Offshore Holdings", "Global Crypto OTC Ltd",
            "Metro Property Management", "BlueWave Logistics", "QuickEscrow Intl",
            "J. Doe Private Wallet", "Nordic Roasters GmbH", "Apex Travel Group", "Unknown Beneficiary #884",
        ]
        dest_countries = ["USA", "UK", "Cayman Islands", "Cyprus", "Germany", "Singapore", "Panama", "Israel", "UAE", "Switzerland"]
        for i in range(count):
            acc = random.choice(ACCOUNTS)
            tag, memo, channel, lo, hi, status = random.choice(TRANSFER_SCENARIOS)
            ts = now - timedelta(minutes=int(spread_minutes * (count - i) / max(count, 1))) if spread_minutes else now
            amount = round(random.uniform(lo, hi), 2)
            dest = random.choice(["Cayman Islands", "Panama", "Cyprus"]) if tag.startswith("FRAUD") else random.choice(dest_countries)
            device = f"dev-tor-{random.randint(100,999)}" if tag == "FRAUD_ATO" else f"dev-ios-{random.randint(1000,9999)}"
            rows.append((
                acc[0], random.choice(receivers), amount, "USD", acc[2], dest,
                channel, memo, device, status, ts
            ))
        return sql, rows

    if use_case_id == "gaming":
        sql = """
            INSERT INTO match_events
                (player_id, game_mode, map_name, score, kills, deaths, latency_ms, chat_message, telemetry_note, recorded_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        modes = ["Ranked 5v5", "Battle Royale", "Capture the Core", "Arena Duels"]
        maps = ["Neon Citadel", "Sunken Foundry", "Orbital Spire", "Frostbite Canyon"]
        for i in range(count):
            plr = random.choice(PLAYERS)
            tag, chat, note = random.choice(GAMING_SCENARIOS)
            ts = now - timedelta(minutes=int(spread_minutes * (count - i) / max(count, 1))) if spread_minutes else now
            kills = random.randint(24, 42) if tag == "CHEAT" else random.randint(2, 19)
            deaths = random.randint(0, 2) if tag == "CHEAT" else random.randint(3, 15)
            score = kills * 150 + random.randint(100, 900)
            latency = random.randint(210, 390) if tag == "LAG_FRUSTRATION" else random.randint(14, 68)
            rows.append((
                plr[0], random.choice(modes), random.choice(maps), score, kills, deaths,
                latency, chat, note, ts
            ))
        return sql, rows

    if use_case_id == "security_events":
        sql = """
            INSERT INTO security_events
                (asset_id, event_time, source_ip, user_principal, event_type, severity, raw_log, analyst_context)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        users = [
            "vp.sales@acme-corp.io", "svc_backup@acme-corp.io", "dev-contractor@acme-corp.io",
            "alice.chen@acme-corp.io", "bob.miller@acme-corp.io", "admin.root@acme-corp.io",
        ]
        for i in range(count):
            asset = random.choice(ORG_ASSETS)
            tag, severity, ev_type, raw_log, ctx = random.choice(SECURITY_SCENARIOS)
            ts = now - timedelta(minutes=int(spread_minutes * (count - i) / max(count, 1))) if spread_minutes else now
            src_ip = f"185.220.{random.randint(10,250)}.{random.randint(2,254)}" if severity in ("HIGH", "CRITICAL") else f"10.24.{random.randint(1,40)}.{random.randint(10,240)}"
            rows.append((
                asset[0], ts, src_ip, random.choice(users), ev_type, severity, raw_log, ctx
            ))
        return sql, rows

    raise ValueError(f"Unknown use case: {use_case_id}")
