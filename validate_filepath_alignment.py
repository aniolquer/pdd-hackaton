#!/usr/bin/env python3
"""
Validate that pdd generate resolves output paths correctly for each module.
This checks that the .pddrc configuration produces the expected output paths
from architecture.json.
"""

import json
import subprocess
import sys
import re
from pathlib import Path

def get_expected_paths():
    """Load expected filepaths from architecture.json"""
    with open('architecture.json', 'r') as f:
        arch = json.load(f)

    paths = {}
    for module in arch:
        # Extract basename from filename
        filename = module['filename']
        basename = re.sub(r'_[A-Za-z]+\.prompt$', '', filename)
        paths[basename] = module['filepath']

    return paths

def get_actual_output_path(basename):
    """Run pdd generate with --help to see what output path would be used"""
    # Use pdd to check where it would output files
    # Since pdd generate needs a prompt file, we'll use the existing ones
    prompt_file = f"prompts/{basename}_*.prompt"

    # Find the actual prompt file
    import glob
    matches = glob.glob(f"prompts/{basename}_*.prompt")
    if not matches:
        return None, f"No prompt file found for {basename}"

    prompt_file = matches[0]

    # Run pdd generate with dry-run (we need to find what flag to use)
    # Actually, let's inspect the .pddrc to determine the output path
    # based on context matching

    # For now, let's extract from .pddrc directly
    return None, None  # Will implement by parsing .pddrc

def parse_pddrc_output_path(basename):
    """Parse .pddrc to find the output path for a given basename"""
    import yaml

    with open('.pddrc', 'r') as f:
        config = yaml.safe_load(f)

    contexts = config.get('contexts', {})

    # Find matching context by checking paths patterns
    for context_name, context_config in contexts.items():
        if context_name == 'default':
            continue

        paths_patterns = context_config.get('paths', [])
        # Check if basename matches any pattern
        for pattern in paths_patterns:
            # Simple glob-style matching
            pattern_regex = pattern.replace('*', '.*')
            if re.match(pattern_regex, basename):
                # Found matching context
                defaults = context_config.get('defaults', {})
                outputs = defaults.get('outputs', {})
                code = outputs.get('code', {})
                path = code.get('path')
                return path, context_name

    return None, None

def main():
    print("=" * 80)
    print("Filepath Alignment Validation")
    print("=" * 80)
    print()

    # Load expected paths
    expected_paths = get_expected_paths()

    print(f"Testing {len(expected_paths)} modules...")
    print()

    all_match = True
    mismatches = []

    for basename, expected_path in sorted(expected_paths.items()):
        actual_path, context = parse_pddrc_output_path(basename)

        match_status = "✓" if actual_path == expected_path else "✗"

        if actual_path == expected_path:
            print(f"{match_status} {basename:25} → {expected_path}")
        else:
            print(f"{match_status} {basename:25}")
            print(f"    Expected: {expected_path}")
            print(f"    Actual:   {actual_path}")
            print(f"    Context:  {context}")
            all_match = False
            mismatches.append({
                'module': basename,
                'expected': expected_path,
                'actual': actual_path,
                'context': context
            })

    print()
    print("=" * 80)
    print("Summary")
    print("=" * 80)
    print(f"Total modules: {len(expected_paths)}")
    print(f"Matches: {len(expected_paths) - len(mismatches)}")
    print(f"Mismatches: {len(mismatches)}")
    print()

    if mismatches:
        print("Mismatches found:")
        for m in mismatches:
            print(f"  - {m['module']}: {m['expected']} != {m['actual']}")
        print()
        return 1
    else:
        print("✓ All filepaths align correctly!")
        print()
        return 0

if __name__ == '__main__':
    sys.exit(main())
