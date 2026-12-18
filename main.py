import argparse
import asyncio
from src.config import Settings
from src.orchestrator import run_tribunal


def main():
    parser = argparse.ArgumentParser(description='Run the independent Tribunal')
    parser.add_argument('--mode', choices=('mock', 'live'), default='mock')
    parser.add_argument('--semantic-review', action='store_true')
    parser.add_argument('--charge-sheet', help='Path to a structured TRB-JS-001 charge-sheet JSON document')
    parser.add_argument('--write-charge-sheet-template', metavar='PATH', help='Write the agreed charge-sheet input template and exit')
    args = parser.parse_args()
    if args.write_charge_sheet_template:
        import json
        from pathlib import Path
        from src.evidence import charge_sheet_template
        Path(args.write_charge_sheet_template).write_text(json.dumps(charge_sheet_template(), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('Charge-sheet template written.')
        return 0
    result = asyncio.run(run_tribunal(Settings.from_env(args.mode, args.semantic_review), charge_sheet=args.charge_sheet))
    print(f'{result.status}: {result.audit["run_directory"]}/result.json')
    return 0 if result.status == 'completed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
