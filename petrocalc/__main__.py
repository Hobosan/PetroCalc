"""Run calculations from the command line or open the local dashboard."""
import argparse
import json
from . import convert, hydrostatic, reynolds, mud_properties, pressure_profile

def main():
    parser = argparse.ArgumentParser(prog="petrocalc", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, fields in [
        ("hydrostatic", ["density_kg_m3", "tvd_m"]),
        ("reynolds", ["density_kg_m3", "viscosity_cp", "diameter_m", "flow_m3_s"]),
        ("mud", ["reading_600", "reading_300"]),
        ("profile", ["density_kg_m3", "tvd_m"]),
    ]:
        p = sub.add_parser(name)
        for field in fields:
            p.add_argument(field, type=float)
    p = sub.add_parser("convert")
    p.add_argument("value", type=float)
    p.add_argument("from_unit")
    p.add_argument("to_unit")
    p = sub.add_parser("serve", help="Start a local-only browser dashboard")
    p.add_argument("--port", type=int, default=8000)
    args = vars(parser.parse_args())
    command = args.pop("command")
    if command == "serve":
        from .server import serve
        serve(args["port"])
        return
    functions = {"hydrostatic": hydrostatic, "reynolds": reynolds,
                 "mud": mud_properties, "profile": pressure_profile, "convert": convert}
    try:
        result = functions[command](**args)
    except (ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))

if __name__ == "__main__":
    main()
