"""
VERA Engine CLI - Command Line Interface
"""

import sys
import argparse
from pathlib import Path
from .core import VeraEngine

__version__ = "0.2.0"


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='VERA Engine - Verifiable, Executable Research Artifact Engine',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  vera verify .                    # Verify current directory
  vera verify /path/to/paper       # Verify specific paper
  vera --version                   # Show version

For more information, visit: https://github.com/flamehaven01/Vera-engine
        """
    )

    parser.add_argument(
        '--version',
        action='version',
        version=f'VERA Engine v{__version__}'
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Verify command
    verify_parser = subparsers.add_parser(
        'verify',
        help='Verify a research paper'
    )
    verify_parser.add_argument(
        'path',
        type=str,
        help='Path to paper repository'
    )
    verify_parser.add_argument(
        '--no-cleanup',
        action='store_true',
        help='Keep Docker images after verification'
    )
    verify_parser.add_argument(
        '--output',
        type=str,
        default='vera_report.json',
        help='Output report filename (default: vera_report.json)'
    )

    # Validate command (only check VERA.yaml syntax)
    validate_parser = subparsers.add_parser(
        'validate',
        help='Validate VERA.yaml configuration only'
    )
    validate_parser.add_argument(
        'path',
        type=str,
        help='Path to paper repository'
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == 'verify':
            print(f"VERA Engine v{__version__}")
            print("=" * 60)

            engine = VeraEngine(args.path)
            success = engine.run(cleanup=not args.no_cleanup)

            if success:
                print("\n✓ Verification completed successfully!")
                sys.exit(0)
            else:
                print("\n✖ Verification failed!")
                sys.exit(1)

        elif args.command == 'validate':
            print(f"VERA Engine v{__version__} - Configuration Validator")
            print("=" * 60)

            engine = VeraEngine(args.path)
            if engine.parse_config():
                print("\n✓ VERA.yaml is valid!")
                sys.exit(0)
            else:
                print("\n✖ VERA.yaml validation failed!")
                sys.exit(1)

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
