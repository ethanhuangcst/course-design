import argparse
import fcntl
import json
import os
import re
import tempfile
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from uuid import uuid4


ZONE = timezone(timedelta(hours=8))
SLOTS = {"am": 0, "pm": 1}


class Rejected(Exception):
    def __init__(self, code):
        self.code = code


def require(value, code):
    if not value:
        raise Rejected(code)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        temporary = Path(f.name)
        try:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def slot(day, period):
    require(isinstance(day, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", day), "invalid_date")
    require(isinstance(period, str) and period in SLOTS, "invalid_slot")
    try:
        return date.fromisoformat(day).toordinal() * 2 + SLOTS[period]
    except ValueError:
        raise Rejected("invalid_date") from None


def bounds(row):
    a = slot(row.get("start_date"), row.get("start_slot"))
    b = slot(row.get("end_date"), row.get("end_slot"))
    require(a <= b, "invalid_range")
    return a, b


def future(value, now):
    day = date.fromordinal(value // 2)
    return datetime.combine(day, time(13 if value % 2 else 9), ZONE) > now


def match(query, *fields):
    return any(query.casefold() in field.casefold() for field in fields)


def public_person(person):
    return {key: person[key] for key in ("person_id", "name", "english_name", "department", "position", "employee_no")}


def public_record(row, devices, people):
    person = people[row["person_id"]]
    return {**row, "equipment_name": devices[row["equipment_id"]]["name"],
            "person_name": person["name"], "english_name": person["english_name"],
            "department": person["department"],
            "status_label": "已取消" if row["status"] == "cancelled" else "已预约"}


def occupied(rows, equipment, a, b, skip=None):
    for row in rows:
        if row["equipment_id"] != equipment or row["status"] != "booked" or row["reservation_id"] == skip:
            continue
        start, end = bounds(row)
        if start <= b and a <= end:
            return True
    return False


def execute(root, request):
    require(isinstance(request, dict), "invalid_request")
    op = request.get("op")
    fields = {
        "devices": {"q"}, "people": {"q"}, "find": {"q", "reservation_id"},
        "availability": {"equipment_id", "start_date", "end_date"},
        "create": {"request_id", "equipment_id", "person_id", "start_date", "start_slot", "end_date", "end_slot", "purpose"},
        "reschedule": {"request_id", "reservation_id", "start_date", "start_slot", "end_date", "end_slot"},
        "cancel": {"request_id", "reservation_id"},
    }
    require(isinstance(op, str) and op in fields, "invalid_operation")
    require(set(request) <= fields[op] | {"op"} and all(isinstance(v, str) for v in request.values()), "invalid_fields")
    devices = {r["equipment_id"]: r for r in load(root / "lab-equipments.json")["equipment"]}
    people = {r["person_id"]: r for r in load(root / "people.json")["people"]}
    q = request.get("q", "").strip()
    if op == "devices":
        return {"items": [r for r in devices.values() if match(q, r["name"], r["equipment_id"])]}
    if op == "people":
        return {"items": [public_person(r) for r in people.values() if match(q, r["name"], r["english_name"], r["department"], r["position"], r["employee_no"], r["person_id"])]}

    target = root / "reservations.json"
    with (root / ".reservations.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        store = load(target)
        rows = store["reservations"]
        now = datetime.now(ZONE)
        if op == "find":
            rid = request.get("reservation_id")
            items = [public_record(r, devices, people) for r in rows if not rid or r["reservation_id"] == rid]
            return {"items": [r for r in items if match(q, *(r[k] for k in ("reservation_id", "equipment_name", "equipment_id", "person_name", "english_name", "department")), people[r["person_id"]]["position"])]}
        if op == "availability":
            eid = request.get("equipment_id")
            require(eid in devices, "device_not_found")
            start_day = request.get("start_date")
            if start_day is None and "end_date" not in request:
                start_day = now.date().isoformat()
                end_day = (now.date() + timedelta(days=6)).isoformat()
            else:
                end_day = request.get("end_date", start_day)
            a, b = slot(start_day, "am"), slot(end_day, "pm")
            require(0 <= b - a < 732, "invalid_query_range")
            free = []
            if devices[eid]["operational_status"] == "in_service":
                for s in range(a, b + 1):
                    if future(s, now) and not occupied(rows, eid, s, s):
                        free.append({"date": date.fromordinal(s // 2).isoformat(), "slot": "pm" if s % 2 else "am"})
            return {"equipment_id": eid, "items": free}

        request_id = request.get("request_id", "")
        require(re.fullmatch(r"[A-Za-z0-9_-]{1,100}", request_id), "invalid_request_id")
        journal = store.setdefault("requests", {})
        if request_id in journal:
            previous = journal[request_id]
            require(previous["input"] == request, "request_id_conflict")
            return {**previous["result"], "replayed": True, "notification": None}

        before = None
        if op == "create":
            eid, pid = request.get("equipment_id"), request.get("person_id")
            require(eid in devices, "device_not_found")
            require(pid in people, "person_not_found")
            record = {"reservation_id": "LAB-R-" + uuid4().hex, "equipment_id": eid,
                      "person_id": pid, "status": "booked"}
            if request.get("purpose", "").strip():
                record["purpose"] = request["purpose"].strip()
        else:
            before = next((r for r in rows if r["reservation_id"] == request.get("reservation_id")), None)
            require(before is not None, "reservation_not_found")
            if before["status"] == "cancelled" and op == "cancel":
                return {"result": "already_cancelled", "reservation": public_record(before, devices, people), "notification": None}
            require(before["status"] == "booked", "reservation_cancelled")
            require(future(bounds(before)[0], now), "reservation_started")
            record = dict(before)
            eid, pid = record["equipment_id"], record["person_id"]

        if op == "cancel":
            record["status"] = "cancelled"
        else:
            for key in ("start_date", "start_slot", "end_date", "end_slot"):
                record[key] = request.get(key)
            a, b = bounds(record)
            require(future(a, now), "slot_started")
            require(devices[eid]["operational_status"] == "in_service", "device_unavailable")
            require(not occupied(rows, eid, a, b, record["reservation_id"]), "slot_conflict")

        record["updated_at"] = now.isoformat()
        result = {"result": op, "reservation": public_record(record, devices, people)}
        if op == "reschedule":
            result["previous"] = public_record(before, devices, people)
        if before is None:
            rows.append(record)
        else:
            rows[rows.index(before)] = record

        admins = [r for r in people.values() if r["lab_admin"] is True]
        addresses = [p["email"].strip().lower() for p in [people[pid], *admins]]
        allowed = sorted({address for address in addresses if re.fullmatch(r"[a-z]+@ethanhuang\.com", address)})
        notification = {"recipients": allowed, "no_admin": not admins,
                        "skipped_recipients": sum(address not in allowed for address in addresses)}
        journal[request_id] = {"input": request, "result": result}
        save(target, store)
        return {**result, "replayed": False, "notification": notification}


SEED_DIR = Path(__file__).resolve().parents[1] / "assets" / "seed"


def initialize(root):
    require(not root.exists() and not root.is_symlink(), "data_directory_exists")
    with tempfile.TemporaryDirectory(prefix=".lab-init-", dir=root.parent) as temp:
        staged = Path(temp) / "data"
        staged.mkdir()
        for name in ("lab-equipments.json", "people.json", "reservations.json"):
            (staged / name).write_bytes((SEED_DIR / name).read_bytes())
        try:
            staged.rename(root)
        except OSError:
            require(not root.exists(), "data_directory_exists")
            raise
    return {"result": "initialized"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--init", action="store_true")
    args = parser.parse_args()
    try:
        require(args.data_dir.is_absolute(), "absolute_data_dir_required")
        root = args.data_dir.resolve()
        seed = SEED_DIR.resolve()
        require(root != seed and seed not in root.parents, "seed_directory_read_only")
        result = initialize(args.data_dir) if args.init else execute(root, json.load(os.sys.stdin))
        print(json.dumps({"ok": True, **result}, ensure_ascii=False))
    except Rejected as exc:
        print(json.dumps({"ok": False, "error": exc.code}))
    except (OSError, KeyError, ValueError, TypeError):
        print(json.dumps({"ok": False, "error": "data_or_io_error"}))


if __name__ == "__main__":
    main()
