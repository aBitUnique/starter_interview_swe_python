from flask import Flask, request  # type: ignore
from datetime import datetime, timezone
from collections import defaultdict
from starter_interview_swe_python.db import Reading, ReadingDict, add_reading, get_readings_in_range

app = Flask(__name__)  # type: ignore

PORT = 3000


@app.post("/data")  # type: ignore
def post_data():
    """Parse plaintext sensor data and store it."""
    try:
        raw_data: str = str(request.get_data(as_text=True))  # type: ignore
        
        if not raw_data or not raw_data.strip():
            return {"success": False}
        
        lines = raw_data.strip().split('\n')
        readings: list[Reading] = []
        
        # Validate all lines before storing anything (atomic operation)
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            parts = line.split()
            if len(parts) != 3:
                return {"success": False}
            
            try:
                timestamp = int(parts[0])
                name = parts[1]
                value = float(parts[2])
                readings.append(Reading(timestamp, name, value))
            except (ValueError, IndexError):
                return {"success": False}
        
        for reading in readings:
            add_reading(reading)
        
        return {"success": True}
    
    except Exception:
        return {"success": False}


@app.get("/data")  # type: ignore
def get_data():
    """Retrieve readings in date range with calculated Power metrics."""
    try:
        from_param = str(request.args.get('from'))  # type: ignore
        to_param = str(request.args.get('to'))  # type: ignore
        
        if not from_param or from_param == 'None' or not to_param or to_param == 'None':
            return {"success": False}
        
        from_dt = _parse_iso_date(from_param)
        to_dt = _parse_iso_date(to_param)
        
        readings = get_readings_in_range(int(from_dt.timestamp()), int(to_dt.timestamp()))
        
        # Group by date for Power calculation
        daily_metrics: defaultdict[str, defaultdict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
        
        for reading in readings:
            dt = datetime.fromtimestamp(reading.timestamp, tz=timezone.utc)
            date_key = dt.date().isoformat()
            daily_metrics[date_key][reading.name].append(reading.value)
        
        # Convert to JSON
        result: list[ReadingDict] = [r.to_dict() for r in readings]
        
        # Add Power readings
        for date_key, metrics in daily_metrics.items():
            if 'Voltage' in metrics and 'Current' in metrics:
                avg_voltage = sum(metrics['Voltage']) / len(metrics['Voltage'])
                avg_current = sum(metrics['Current']) / len(metrics['Current'])
                
                # Power reading at midnight for this day
                date_dt = datetime.fromisoformat(date_key).replace(tzinfo=timezone.utc)
                result.append({
                    "time": date_dt.isoformat(timespec='milliseconds').replace('+00:00', 'Z'),
                    "name": "Power",
                    "value": avg_voltage * avg_current
                })
        
        return result
    
    except Exception:
        return {"success": False}


def _parse_iso_date(date_str: str) -> datetime:
    """Parse ISO date/datetime string to datetime object."""
    # Handle both date-only and datetime formats
    try:
        return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    except ValueError:
        # Date only - add timezone
        return datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc)


if __name__ == "__main__":
    app.run(port=PORT)  # type: ignore
