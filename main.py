import argparse
import asyncio
import sys
from pathlib import Path
from src.config import Settings
from src.orchestrator import run_tribunal
from src.storage import StorageError, load_stored_result


def main():
    parser = argparse.ArgumentParser(description='Run the independent Tribunal')
    parser.add_argument('--mode', choices=('mock', 'live'), default='mock')
    parser.add_argument('--version', choices=('v1', 'v2'), default='v1', help='v1: shared model; v2: seven distinct models')
    parser.add_argument('--semantic-review', action='store_true')
    parser.add_argument('--charge-sheet', help='Path to a structured TRB-JS-001 charge-sheet JSON document')
    parser.add_argument('--write-charge-sheet-template', metavar='PATH', help='Write the agreed charge-sheet input template and exit')
    parser.add_argument('--inspect-run', type=Path, metavar='DIRECTORY', help='Check a saved run without executing agents')
    args = parser.parse_args()
    if args.inspect_run is not None:
        try:
            saved = load_stored_result(args.inspect_run.resolve() / 'result.json')
        except (OSError, ValueError):
            print('Storage check failed: incomplete, inconsistent or unreadable run.', file=sys.stderr)
            return 1
        print(f"Unverified stored run {saved['run_id']} ({saved['mode']}): {saved['execution_state']}")
        return 0 if saved['execution_state'] == 'COMPLETED' else 1
    if args.write_charge_sheet_template:
        import json
        from src.evidence import charge_sheet_template
        Path(args.write_charge_sheet_template).write_text(json.dumps(charge_sheet_template(), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('Charge-sheet template written.')
        return 0
    try:
        result = asyncio.run(run_tribunal(Settings.from_env(args.mode, args.semantic_review, args.version), charge_sheet=args.charge_sheet))
    except StorageError as exc:
        print(f"FAILED ({exc.run_id}): {exc}", file=sys.stderr)
        return 1
    except (ValueError, OSError):
        print('Preflight failed. Check model assignments, limits, credentials and the authorized case files.', file=sys.stderr)
        return 1
    print(f'{result.status}: {result.audit["run_directory"]}/result.json ({args.version})')
    return 0 if result.status == 'completed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
